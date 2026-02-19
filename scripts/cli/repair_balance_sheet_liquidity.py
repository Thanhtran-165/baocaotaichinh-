#!/usr/bin/env python3
"""
Repair balance sheet liquidity semantics (offline).

Context (data limits):
    In some DB snapshots, `balance_sheet.liabilities_current` is semantically unreliable
    (often mapped to a sub-component, causing current ratio outliers 20x+).
    When totals are available, we can derive:
        liabilities_current ~= liabilities_total - liabilities_non_current

What this script does:
    - Creates a copy of the input DB (default: project vietnam_stocks.db) to a new output DB
    - Updates ONLY `balance_sheet` annual candidates (quarter IS NULL) where:
        * totals are available and consistent
        * liabilities_current is missing/<=0 OR reported current ratio is an extreme outlier (>20x)
          and the derived ratio improves plausibility
    - Prints before/after stats similar to the QA check `liquidity_extremes`

Usage:
    python3 scripts/cli/repair_balance_sheet_liquidity.py --output vietnam_stocks_liquidity_fixed.db
    VIETNAM_STOCK_DB_PATH=/path/to/vietnam_stocks.db python3 scripts/cli/repair_balance_sheet_liquidity.py --output repaired.db
"""

from __future__ import annotations

import argparse
import os
import shutil
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from stock_database.paths import default_db_path  # noqa: E402


@dataclass(frozen=True)
class LiquidityStats:
    total_rows: int
    raw_outliers: int
    derived_outliers: int
    fixable_by_totals: int

    def fmt(self) -> str:
        if self.total_rows <= 0:
            return "No annual balance_sheet rows to evaluate liquidity"
        raw_rate = (self.raw_outliers / self.total_rows) * 100
        derived_rate = (self.derived_outliers / self.total_rows) * 100
        return (
            f"Raw outliers: {self.raw_outliers}/{self.total_rows} ({raw_rate:.2f}%) | "
            f"Effective (derived) outliers: {self.derived_outliers}/{self.total_rows} ({derived_rate:.2f}%) | "
            f"Fixable by totals: {self.fixable_by_totals}"
        )


def _compute_liquidity_stats(conn: sqlite3.Connection) -> LiquidityStats:
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM balance_sheet
        WHERE quarter IS NULL
          AND asset_current IS NOT NULL
          AND (
                (liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                 AND liabilities_total > liabilities_non_current
                 AND (liabilities_total - liabilities_non_current) > 0)
             OR (liabilities_current IS NOT NULL AND liabilities_current > 0)
          )
        """
    )
    total_rows = int(cur.fetchone()[0] or 0)

    cur.execute(
        """
        SELECT COUNT(*)
        FROM balance_sheet
        WHERE quarter IS NULL
          AND asset_current IS NOT NULL
          AND liabilities_current IS NOT NULL
          AND liabilities_current > 0
          AND (asset_current / liabilities_current) > 20
        """
    )
    raw_outliers = int(cur.fetchone()[0] or 0)

    cur.execute(
        """
        SELECT COUNT(*)
        FROM balance_sheet
        WHERE quarter IS NULL
          AND asset_current IS NOT NULL
          AND (
                CASE
                  WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                       AND liabilities_total > liabilities_non_current
                       AND (liabilities_total - liabilities_non_current) > 0
                  THEN (liabilities_total - liabilities_non_current)
                  ELSE liabilities_current
                END
              ) IS NOT NULL
          AND (
                CASE
                  WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                       AND liabilities_total > liabilities_non_current
                       AND (liabilities_total - liabilities_non_current) > 0
                  THEN (liabilities_total - liabilities_non_current)
                  ELSE liabilities_current
                END
              ) > 0
          AND (
                asset_current / (
                  CASE
                    WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                         AND liabilities_total > liabilities_non_current
                         AND (liabilities_total - liabilities_non_current) > 0
                    THEN (liabilities_total - liabilities_non_current)
                    ELSE liabilities_current
                  END
                )
              ) > 20
        """
    )
    derived_outliers = int(cur.fetchone()[0] or 0)

    cur.execute(
        """
        SELECT COUNT(*)
        FROM balance_sheet
        WHERE quarter IS NULL
          AND asset_current IS NOT NULL
          AND liabilities_current IS NOT NULL
          AND liabilities_current > 0
          AND (asset_current / liabilities_current) > 20
          AND liabilities_total IS NOT NULL
          AND liabilities_non_current IS NOT NULL
          AND liabilities_total > liabilities_non_current
          AND (liabilities_total - liabilities_non_current) > 0
        """
    )
    fixable_by_totals = int(cur.fetchone()[0] or 0)

    return LiquidityStats(
        total_rows=total_rows,
        raw_outliers=raw_outliers,
        derived_outliers=derived_outliers,
        fixable_by_totals=fixable_by_totals,
    )


def _repair_liabilities_current(conn: sqlite3.Connection) -> int:
    """
    Update liabilities_current using derived totals when it is missing/unreliable.

    Returns:
        Number of rows changed.
    """
    before = conn.total_changes
    conn.execute(
        """
        UPDATE balance_sheet
        SET liabilities_current = (liabilities_total - liabilities_non_current)
        WHERE quarter IS NULL
          AND asset_current IS NOT NULL
          AND liabilities_total IS NOT NULL
          AND liabilities_non_current IS NOT NULL
          AND liabilities_total > liabilities_non_current
          AND (liabilities_total - liabilities_non_current) > 0
          AND (
                liabilities_current IS NULL
             OR liabilities_current <= 0
             OR (
                  liabilities_current > 0
              AND (asset_current / liabilities_current) > 20
              AND (
                    (asset_current / (liabilities_total - liabilities_non_current)) <= 20
                 OR (asset_current / (liabilities_total - liabilities_non_current)) < (asset_current / liabilities_current)
              )
             )
          )
        """
    )
    return conn.total_changes - before


def main() -> int:
    parser = argparse.ArgumentParser(description="Repair balance_sheet liquidity semantics (offline).")
    parser.add_argument(
        "--input",
        dest="input_db",
        default=None,
        help="Input DB path (default: VIETNAM_STOCK_DB_PATH/VSW_DB_PATH or project vietnam_stocks.db)",
    )
    parser.add_argument(
        "--output",
        dest="output_db",
        required=True,
        help="Output (repaired) DB path (will be created; must not exist)",
    )
    args = parser.parse_args()

    input_db = Path(args.input_db).expanduser().resolve() if args.input_db else default_db_path()
    output_db = Path(args.output_db).expanduser().resolve()

    if not input_db.exists():
        print(f"[ERROR] Input DB not found: {input_db}")
        return 2

    if output_db.exists():
        print(f"[ERROR] Output DB already exists: {output_db}")
        return 2

    if input_db == output_db:
        print("[ERROR] --output must be different from --input (refuse in-place repair).")
        return 2

    output_db.parent.mkdir(parents=True, exist_ok=True)

    env = os.getenv("VIETNAM_STOCK_DB_PATH") or os.getenv("VSW_DB_PATH")
    print("== Repair balance_sheet liquidity semantics ==")
    print(f"- Project root: {PROJECT_ROOT}")
    print(f"- Env override: {env!r} (VIETNAM_STOCK_DB_PATH/VSW_DB_PATH)")
    print(f"- Input DB:  {input_db}")
    print(f"- Output DB: {output_db}")

    print("\n[1/3] Copy DB...")
    shutil.copy2(input_db, output_db)

    print("\n[2/3] Compute BEFORE stats...")
    conn = sqlite3.connect(str(output_db))
    try:
        before = _compute_liquidity_stats(conn)
        print(before.fmt())

        print("\n[3/3] Apply repair (UPDATE balance_sheet.liabilities_current)...")
        conn.execute("BEGIN")
        changed = _repair_liabilities_current(conn)
        conn.commit()
        print(f"Rows updated: {changed:,}")

        after = _compute_liquidity_stats(conn)
        print("\nAFTER:")
        print(after.fmt())
    finally:
        conn.close()

    print("\nNext:")
    print(f"- Use repaired DB by setting: VIETNAM_STOCK_DB_PATH='{output_db}'")
    print(f"- Run QA: python3 webapp/tools/data_qa_checks.py '{output_db}' outputs/qa_report_repaired.txt")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

