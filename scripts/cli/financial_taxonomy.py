#!/usr/bin/env python3
"""
Export/inspect full financial taxonomy (ratios + statements) + industry profiles.

Usage:
  python3 scripts/cli/financial_taxonomy.py --summary
  python3 scripts/cli/financial_taxonomy.py --export outputs/financial_taxonomy.json
  python3 scripts/cli/financial_taxonomy.py --symbol VCB
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List, Optional


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from stock_database.paths import default_db_path  # noqa: E402
from stock_database.financial_taxonomy import (  # noqa: E402
    BALANCE_SHEET_METRICS,
    CASH_FLOW_STATEMENT_METRICS,
    FINANCIAL_RATIOS_METRICS,
    GROUPS,
    INCOME_STATEMENT_METRICS,
    industry_profile,
    metric_for,
    metric_for_financial_ratios_column,
    validate_industry_profile,
)


METADATA_COLUMNS = {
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

STATEMENT_METADATA_COLUMNS = {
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


def get_financial_ratios_columns(conn: sqlite3.Connection) -> List[str]:
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(financial_ratios)")
    cols = [row[1] for row in cur.fetchall()]
    return cols


def get_table_columns(conn: sqlite3.Connection, table: str) -> List[str]:
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    return [row[1] for row in cur.fetchall()]


def get_industries(conn: sqlite3.Connection) -> List[str]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT DISTINCT icb_name3
        FROM stock_industry
        WHERE icb_name3 IS NOT NULL AND TRIM(icb_name3) != ''
        ORDER BY icb_name3
        """
    )
    return [row[0] for row in cur.fetchall()]


def get_symbol_industry(conn: sqlite3.Connection, symbol: str) -> Optional[str]:
    cur = conn.cursor()
    cur.execute(
        """
        SELECT icb_name3
        FROM stock_industry
        WHERE ticker = ?
        LIMIT 1
        """,
        (symbol,),
    )
    row = cur.fetchone()
    return row[0] if row else None


def build_export(conn: sqlite3.Connection) -> Dict:
    ratio_columns = get_financial_ratios_columns(conn)
    ratio_metric_columns = [c for c in ratio_columns if c not in METADATA_COLUMNS]

    column_map = []
    unknown_columns = []
    for col in ratio_metric_columns:
        metric = metric_for_financial_ratios_column(col)
        if metric is None:
            unknown_columns.append(col)
            continue
        column_map.append(
            {
                "column": col,
                "id": metric.id,
                "group": metric.group,
                "label": metric.label,
                "unit": metric.unit,
                "description": metric.description,
            }
        )

    bs_columns = get_table_columns(conn, "balance_sheet")
    is_columns = get_table_columns(conn, "income_statement")
    cf_columns = get_table_columns(conn, "cash_flow_statement")
    bs_metric_columns = [c for c in bs_columns if c not in STATEMENT_METADATA_COLUMNS]
    is_metric_columns = [c for c in is_columns if c not in STATEMENT_METADATA_COLUMNS]
    cf_metric_columns = [c for c in cf_columns if c not in STATEMENT_METADATA_COLUMNS]

    industries = get_industries(conn)
    industry_profiles: Dict[str, Dict[str, List[str]]] = {}
    industry_profile_unknown: Dict[str, Dict[str, List[str]]] = {}
    for ind in industries:
        profile = industry_profile(ind)
        industry_profiles[ind] = profile
        unknown = validate_industry_profile(profile)
        if unknown:
            industry_profile_unknown[ind] = unknown

    return {
        "groups": GROUPS,
        "metrics": {
            "financial_ratios": {mid: FINANCIAL_RATIOS_METRICS[mid].__dict__ for mid in sorted(FINANCIAL_RATIOS_METRICS.keys())},
            "balance_sheet": {mid: BALANCE_SHEET_METRICS[mid].__dict__ for mid in sorted(BALANCE_SHEET_METRICS.keys())},
            "income_statement": {mid: INCOME_STATEMENT_METRICS[mid].__dict__ for mid in sorted(INCOME_STATEMENT_METRICS.keys())},
            "cash_flow_statement": {mid: CASH_FLOW_STATEMENT_METRICS[mid].__dict__ for mid in sorted(CASH_FLOW_STATEMENT_METRICS.keys())},
        },
        "financial_ratios": {
            "metadata_columns": sorted(METADATA_COLUMNS),
            "db_columns": ratio_columns,
            "metric_columns": ratio_metric_columns,
            "column_map": column_map,
            "unknown_metric_columns": unknown_columns,
        },
        "balance_sheet": {
            "metadata_columns": sorted(STATEMENT_METADATA_COLUMNS),
            "db_columns": bs_columns,
            "metric_columns": bs_metric_columns,
            "unknown_metric_columns": [c for c in bs_metric_columns if metric_for("balance_sheet", c) is None],
        },
        "income_statement": {
            "metadata_columns": sorted(STATEMENT_METADATA_COLUMNS),
            "db_columns": is_columns,
            "metric_columns": is_metric_columns,
            "unknown_metric_columns": [c for c in is_metric_columns if metric_for("income_statement", c) is None],
        },
        "cash_flow_statement": {
            "metadata_columns": sorted(STATEMENT_METADATA_COLUMNS),
            "db_columns": cf_columns,
            "metric_columns": cf_metric_columns,
            "unknown_metric_columns": [c for c in cf_metric_columns if metric_for("cash_flow_statement", c) is None],
        },
        "industry_profiles": industry_profiles,
        "industry_profile_unknown_metrics": industry_profile_unknown,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Financial ratios taxonomy + industry profiles")
    parser.add_argument("--db", default=None, help="Override DB path (else uses default_db_path/env)")
    parser.add_argument("--export", default=None, help="Write JSON export to path")
    parser.add_argument("--summary", action="store_true", help="Print summary")
    parser.add_argument("--symbol", default=None, help="Print profile for one symbol (ex: VCB)")
    args = parser.parse_args()

    db_path = Path(args.db).expanduser().resolve() if args.db else default_db_path()
    if not db_path.exists():
        print(f"❌ DB not found: {db_path}")
        return 1

    conn = sqlite3.connect(str(db_path))
    try:
        payload = build_export(conn)

        if args.summary:
            ratios = payload["financial_ratios"]
            print(f"DB: {db_path}")
            print(f"Groups: {len(payload['groups'])}")
            print(
                "Metrics defined: "
                f"ratios={len(payload['metrics']['financial_ratios'])}, "
                f"bs={len(payload['metrics']['balance_sheet'])}, "
                f"is={len(payload['metrics']['income_statement'])}, "
                f"cf={len(payload['metrics']['cash_flow_statement'])}"
            )
            print(f"financial_ratios columns: {len(ratios['db_columns'])}")
            print(f"financial_ratios metric columns: {len(ratios['metric_columns'])}")
            if ratios["unknown_metric_columns"]:
                print(f"⚠️  Unknown metric columns: {', '.join(ratios['unknown_metric_columns'])}")
            for t in ["balance_sheet", "income_statement", "cash_flow_statement"]:
                block = payload[t]
                print(f"{t} metric columns: {len(block['metric_columns'])}")
                if block["unknown_metric_columns"]:
                    print(f"⚠️  {t} unknown columns: {', '.join(block['unknown_metric_columns'])}")
            print(f"Industries (icb_name3): {len(payload['industry_profiles'])}")

        if args.symbol:
            symbol = args.symbol.strip().upper()
            icb = get_symbol_industry(conn, symbol)
            profile = industry_profile(icb)
            unknown = validate_industry_profile(profile)
            print(f"\nSymbol: {symbol}")
            print(f"Industry (icb_name3): {icb}")
            for table, cols in profile.items():
                print(f"\n{table} ({len(cols)}):")
                for col in cols:
                    m = FINANCIAL_RATIOS_METRICS.get(col) if table == "financial_ratios" else metric_for(table, col)
                    if m:
                        print(f"- {col} [{m.group}] {m.label} ({m.unit})")
                    else:
                        print(f"- {col} [UNKNOWN]")

            if unknown:
                print("\n⚠️  Unknown columns in profile:")
                for table, cols in unknown.items():
                    print(f"- {table}: {', '.join(cols)}")

        if args.export:
            out = Path(args.export)
            if not out.is_absolute():
                out = PROJECT_ROOT / out
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"\n✅ Wrote: {out}")

        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
