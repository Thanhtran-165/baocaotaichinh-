#!/usr/bin/env python3
"""
Project "doctor" - kiểm tra nhanh tính nhất quán của Báo cáo tài chính.

Checks:
- DB path (default + env override) và file tồn tại
- SQLite schema: các bảng bắt buộc có tồn tại
- Một số sanity counts (nhanh)
- Cảnh báo DB template rỗng trong `stock_database/`
- Kiểm tra các entrypoints trong `scripts/cli`

Usage:
  python3 scripts/doctor.py
  VIETNAM_STOCK_DB_PATH=/path/to/vietnam_stocks.db python3 scripts/doctor.py
"""

from __future__ import annotations

import os
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from stock_database.paths import default_db_path  # noqa: E402
from stock_database.schema import CREATE_TABLES_SQL  # noqa: E402
from stock_database.financial_taxonomy import (  # noqa: E402
    FINANCIAL_RATIOS_METRICS,
    metric_for,
    metric_for_financial_ratios_column,
)


@dataclass(frozen=True)
class CheckResult:
    level: str  # "OK" | "WARN" | "ERROR"
    message: str


def _fmt_bytes(num: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f}{unit}" if unit != "B" else f"{int(size)}B"
        size /= 1024
    return f"{num}B"


def _print_results(title: str, results: Iterable[CheckResult]) -> tuple[int, int]:
    errors = 0
    warnings = 0
    print(f"\n== {title} ==")
    for r in results:
        print(f"[{r.level}] {r.message}")
        if r.level == "ERROR":
            errors += 1
        elif r.level == "WARN":
            warnings += 1
    return errors, warnings


def check_db_path() -> tuple[list[CheckResult], Path | None]:
    results: list[CheckResult] = []

    env_value = os.getenv("VIETNAM_STOCK_DB_PATH") or os.getenv("VSW_DB_PATH")
    results.append(
        CheckResult(
            "OK",
            f"Project root: {PROJECT_ROOT}",
        )
    )
    results.append(
        CheckResult(
            "OK",
            f"Env override: {env_value!r} (VIETNAM_STOCK_DB_PATH/VSW_DB_PATH)",
        )
    )

    db = default_db_path()
    if not db.exists():
        results.append(CheckResult("ERROR", f"DB not found: {db}"))
        return results, None

    size = db.stat().st_size
    results.append(CheckResult("OK", f"DB path: {db} ({_fmt_bytes(size)})"))
    if size < 1024 * 1024:
        results.append(
            CheckResult(
                "WARN",
                "DB size < 1MB: có thể là DB rỗng/template. Nếu đúng, hãy trỏ VIETNAM_STOCK_DB_PATH tới DB thật.",
            )
        )

    return results, db


def check_template_db() -> list[CheckResult]:
    results: list[CheckResult] = []
    template_db = PROJECT_ROOT / "stock_database" / "vietnam_stocks.db"
    if not template_db.exists():
        results.append(CheckResult("OK", "No template DB at stock_database/vietnam_stocks.db"))
        return results

    size = template_db.stat().st_size
    if size < 1024 * 1024:
        results.append(
            CheckResult(
                "WARN",
                f"Template DB detected: {template_db} ({_fmt_bytes(size)}). File này thường là DB rỗng (schema-only).",
            )
        )
    else:
        results.append(CheckResult("OK", f"stock_database/vietnam_stocks.db exists ({_fmt_bytes(size)})"))
    return results


def check_scripts() -> list[CheckResult]:
    results: list[CheckResult] = []
    expected = [
        PROJECT_ROOT / "scripts" / "cli" / "start_data_loading.py",
        PROJECT_ROOT / "scripts" / "cli" / "update_price_history.py",
        PROJECT_ROOT / "scripts" / "cli" / "update_company_info.py",
        PROJECT_ROOT / "scripts" / "cli" / "update_financial_reports.py",
        PROJECT_ROOT / "scripts" / "cli" / "migrate_financial_reports.py",
        PROJECT_ROOT / "scripts" / "cli" / "cleanup_delisted_stocks.py",
    ]
    for p in expected:
        if p.exists():
            results.append(CheckResult("OK", f"Found script: {p.relative_to(PROJECT_ROOT)}"))
        else:
            results.append(CheckResult("ERROR", f"Missing script: {p.relative_to(PROJECT_ROOT)}"))
    return results


def check_schema(db_path: Path) -> list[CheckResult]:
    results: list[CheckResult] = []

    required_tables = sorted(CREATE_TABLES_SQL.keys())
    try:
        con = sqlite3.connect(str(db_path))
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        existing = {r[0] for r in cur.fetchall()}

        missing = [t for t in required_tables if t not in existing]
        if missing:
            results.append(
                CheckResult(
                    "ERROR",
                    f"Missing tables ({len(missing)}): {', '.join(missing[:20])}{'...' if len(missing) > 20 else ''}",
                )
            )
        else:
            results.append(CheckResult("OK", f"All required tables present ({len(required_tables)})"))

        # Common pitfall: old table name
        if "price_history" in existing and "stock_price_history" not in existing:
            results.append(
                CheckResult(
                    "WARN",
                    "Detected table `price_history` but missing `stock_price_history` (schema mismatch risk).",
                )
            )

        # Light sanity counts (fast)
        for table in ["stocks", "company_overview", "stock_price_history", "balance_sheet"]:
            if table not in existing:
                continue
            try:
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                cnt = cur.fetchone()[0]
                results.append(CheckResult("OK", f"Row count {table}: {cnt:,}"))
            except Exception as e:
                results.append(CheckResult("WARN", f"Could not COUNT(*) on {table}: {e}"))

    except Exception as e:
        results.append(CheckResult("ERROR", f"SQLite open/check failed: {e}"))
    finally:
        try:
            con.close()
        except Exception:
            pass

    return results


def check_financial_taxonomy(db_path: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    try:
        con = sqlite3.connect(str(db_path))
        cur = con.cursor()
        metadata = {
            "id",
            "symbol",
            "period",
            "year",
            "quarter",
            "data_json",
            "source",
            "created_at",
            "updated_at",
        }

        def table_cols(table: str) -> list[str]:
            cur.execute(f"PRAGMA table_info({table})")
            return [row[1] for row in cur.fetchall()]

        ratio_cols = table_cols("financial_ratios")
        ratio_metric_cols = [c for c in ratio_cols if c not in metadata]

        unknown_cols = [c for c in ratio_metric_cols if metric_for_financial_ratios_column(c) is None]
        if unknown_cols:
            results.append(
                CheckResult(
                    "WARN",
                    f"Unclassified financial_ratios columns ({len(unknown_cols)}): {', '.join(unknown_cols)}",
                )
            )
        else:
            results.append(CheckResult("OK", f"All financial_ratios columns classified ({len(ratio_metric_cols)})"))

        # Ensure taxonomy doesn't define dead metrics (not present in DB)
        defined = set(FINANCIAL_RATIOS_METRICS.keys())
        present = set(ratio_metric_cols)
        dead = sorted(defined - present)
        if dead:
            results.append(
                CheckResult(
                    "WARN",
                    f"Taxonomy defines metrics not present in DB ({len(dead)}): {', '.join(dead)}",
                )
            )
        else:
            results.append(CheckResult("OK", "Taxonomy metrics match DB columns"))

        # Statements coverage
        for table in ["balance_sheet", "income_statement", "cash_flow_statement"]:
            cols = table_cols(table)
            metric_cols = [c for c in cols if c not in metadata]
            unknown = [c for c in metric_cols if metric_for(table, c) is None]
            if unknown:
                results.append(
                    CheckResult(
                        "WARN",
                        f"Unclassified {table} columns ({len(unknown)}): {', '.join(unknown)}",
                    )
                )
            else:
                results.append(CheckResult("OK", f"All {table} columns classified ({len(metric_cols)})"))

        # Data completeness warning (ratios commonly break due to mapping/source changes)
        try:
            for col in ["roe", "price_to_earnings", "price_to_book"]:
                if col not in ratio_metric_cols:
                    continue
                cur.execute(f"SELECT COUNT(*) FROM financial_ratios WHERE {col} IS NOT NULL")
                nn = cur.fetchone()[0]
                if nn == 0:
                    results.append(CheckResult("WARN", f"financial_ratios.{col} has 0 non-null rows (mapping/source issue?)"))
        except Exception:
            pass

    except Exception as e:
        results.append(CheckResult("ERROR", f"Financial taxonomy check failed: {e}"))
    finally:
        try:
            con.close()
        except Exception:
            pass

    return results


def main() -> int:
    all_errors = 0
    all_warnings = 0

    r_db, db_path = check_db_path()
    e, w = _print_results("DB Path", r_db)
    all_errors += e
    all_warnings += w

    e, w = _print_results("Scripts", check_scripts())
    all_errors += e
    all_warnings += w

    e, w = _print_results("Template DB", check_template_db())
    all_errors += e
    all_warnings += w

    if db_path is not None:
        e, w = _print_results("Schema", check_schema(db_path))
        all_errors += e
        all_warnings += w

        e, w = _print_results("Financial Taxonomy", check_financial_taxonomy(db_path))
        all_errors += e
        all_warnings += w

    print("\n== Summary ==")
    print(f"Errors: {all_errors}")
    print(f"Warnings: {all_warnings}")
    return 1 if all_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
