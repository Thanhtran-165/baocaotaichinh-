#!/usr/bin/env python3
"""
Walk-forward backtest CLI (quality+value composite).

Usage:
  python3 scripts/cli/backtest_quality_value.py --start 2018 --end 2025 --top-n 30 --output outputs/backtest_qv.json
  VIETNAM_STOCK_DB_PATH=/path/to/db python3 scripts/cli/backtest_quality_value.py --start 2018 --end 2025 --output outputs/backtest_qv.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from stock_database.paths import default_db_path  # noqa: E402
from webapp.analysis.backtest_harness import BacktestConfig, run_quality_value_backtest  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Walk-forward backtest: quality+value composite (financial_ratios + price closes).")
    parser.add_argument("--db", dest="db_path", default=None, help="SQLite DB path (defaults to VIETNAM_STOCK_DB_PATH or project vietnam_stocks.db)")
    parser.add_argument("--start", dest="start", type=int, required=True, help="Start holding year (portfolio held in this year)")
    parser.add_argument("--end", dest="end", type=int, required=True, help="End holding year (inclusive)")
    parser.add_argument("--top-n", dest="top_n", type=int, default=30, help="Top N selected each year (default: 30)")
    parser.add_argument("--benchmark", dest="benchmark", default="VNINDEX", help="Benchmark symbol (default: VNINDEX; set empty to disable)")
    parser.add_argument("--min-coverage", dest="min_cov", type=int, default=3, help="Min signal component coverage (default: 3)")
    parser.add_argument("--output", dest="output", required=True, help="Output JSON path")
    args = parser.parse_args()

    db_path = Path(args.db_path).expanduser().resolve() if args.db_path else default_db_path()
    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cfg = BacktestConfig(
        start_hold_year=int(args.start),
        end_hold_year=int(args.end),
        top_n=max(5, int(args.top_n)),
        benchmark_symbol=(args.benchmark or None),
        min_signal_coverage=max(1, int(args.min_cov)),
    )

    report = run_quality_value_backtest(db_path, cfg)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = report.get("summary", {})
    print("== Backtest complete ==")
    print(f"- DB: {db_path}")
    print(f"- Output: {out_path}")
    print(
        f"- Years: {summary.get('years')} | "
        f"CAGR: {summary.get('cagr')} | "
        f"Sharpe: {summary.get('sharpe')} | "
        f"IC(mean): {summary.get('ic_mean_spearman')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

