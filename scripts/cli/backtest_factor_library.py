#!/usr/bin/env python3
"""
P2 Backtest CLI — factor library with investability + total return (cash dividends).

Examples:
  python3 scripts/cli/backtest_factor_library.py --start 2018 --end 2025 --top-n 30 --output outputs/backtest_factors_2018_2025.json
  python3 scripts/cli/backtest_factor_library.py --start 2021 --end 2025 --strategies quality_value,momentum --min-adtv-vnd 500000000 --output outputs/backtest_selected.json
  VIETNAM_STOCK_DB_PATH=/path/to/db python3 scripts/cli/backtest_factor_library.py --start 2018 --end 2025 --output outputs/backtest.json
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
from webapp.analysis.backtest_factor_library import (  # noqa: E402
    DEFAULT_FACTOR_LIBRARY,
    FactorBacktestConfig,
    InvestabilityFilters,
    PortfolioAggregation,
    SelectionConstraints,
    SignalRobustness,
    TransactionCostModel,
    run_factor_library_backtest,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="P2 factor backtest (cash-div total return, investability filters, TC, IC/IR).")
    parser.add_argument("--db", dest="db_path", default=None, help="SQLite DB path (defaults to VIETNAM_STOCK_DB_PATH or project vietnam_stocks.db)")
    parser.add_argument("--start", dest="start", type=int, required=True, help="Start holding year")
    parser.add_argument("--end", dest="end", type=int, required=True, help="End holding year (inclusive)")
    parser.add_argument("--top-n", dest="top_n", type=int, default=30, help="Top N selected each year (default: 30)")
    parser.add_argument("--benchmark", dest="benchmark", default="VNINDEX", help="Benchmark symbol (default: VNINDEX; set empty to disable)")
    parser.add_argument("--return-mode", dest="return_mode", default="total_return_cash_div", choices=["price", "total_return_cash_div"])
    parser.add_argument("--formation-lag-years", dest="lag", type=int, default=1, help="Formation lag in years (default: 1; use 2 for lag sensitivity)")
    parser.add_argument("--min-coverage", dest="min_cov", type=int, default=3, help="Min signal component coverage (default: 3)")
    parser.add_argument("--close-scale-vnd", dest="close_scale", type=float, default=1000.0, help="Convert close -> VND (default: 1000; close appears to be thousand VND)")

    # Signal robustness
    parser.add_argument("--robust-method", dest="robust_method", default="none", choices=["none", "winsorize", "mad_clip"])
    parser.add_argument("--winsorize-pct", dest="winsorize_pct", type=float, default=1.0, help="Winsorize percentile for signal inputs (default: 1.0)")
    parser.add_argument("--mad-z", dest="mad_z", type=float, default=6.0, help="MAD clip z-threshold for signal inputs (default: 6.0)")

    # Portfolio aggregation
    parser.add_argument("--agg-method", dest="agg_method", default="mean", choices=["mean", "median", "trimmed_mean"])
    parser.add_argument("--trimmed-mean-pct", dest="trim_pct", type=float, default=0.10, help="Trimmed mean fraction (default: 0.10)")

    # Selection constraints
    parser.add_argument("--industry-cap", dest="industry_cap", type=float, default=None, help="Enable industry cap selection (max weight per industry, e.g. 0.30)")

    # Investability (signal-year; look-ahead safe)
    parser.add_argument("--min-trading-days", dest="min_td", type=int, default=120)
    parser.add_argument("--max-start-gap-days", dest="max_sg", type=int, default=10)
    parser.add_argument("--max-end-gap-days", dest="max_eg", type=int, default=10)
    parser.add_argument("--min-adtv-vnd", dest="min_adtv", type=float, default=200_000_000.0, help="Min avg daily traded value (VND/day) in formation year")
    parser.add_argument("--max-zero-volume-frac", dest="max_zv", type=float, default=0.05)
    parser.add_argument("--max-stale-close-frac", dest="max_sc", type=float, default=0.20)

    # Transaction costs
    parser.add_argument("--no-tc", dest="no_tc", action="store_true", help="Disable transaction costs model")
    parser.add_argument("--tc-bps-per-side", dest="tc_bps", type=float, default=10.0, help="Transaction costs in bps per side (default: 10)")

    # Strategy selection
    parser.add_argument(
        "--strategies",
        dest="strategies",
        default="",
        help="Comma-separated factor ids (default: all). Available: " + ",".join([s.id for s in DEFAULT_FACTOR_LIBRARY]),
    )

    parser.add_argument("--output", dest="output", required=True, help="Output JSON path")
    parser.add_argument("--no-yearly", dest="no_yearly", action="store_true", help="Omit yearly details to reduce output size")
    args = parser.parse_args()

    db_path = Path(args.db_path).expanduser().resolve() if args.db_path else default_db_path()
    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    invest_signal = InvestabilityFilters(
        min_trading_days=max(1, int(args.min_td)),
        max_start_gap_days=max(0, int(args.max_sg)),
        max_end_gap_days=max(0, int(args.max_eg)),
        min_avg_dollar_volume_vnd=(float(args.min_adtv) if args.min_adtv is not None else None),
        max_zero_volume_frac=max(0.0, float(args.max_zv)),
        max_stale_close_frac=max(0.0, float(args.max_sc)),
    )

    tc_model = TransactionCostModel(enabled=(not args.no_tc), cost_bps_per_side=float(args.tc_bps))

    robust = SignalRobustness(method=str(args.robust_method), winsorize_pct=float(args.winsorize_pct), mad_z=float(args.mad_z))
    agg = PortfolioAggregation(method=str(args.agg_method), trimmed_mean_pct=float(args.trim_pct))
    selection = (
        SelectionConstraints(method="industry_cap", industry_max_weight=float(args.industry_cap))
        if args.industry_cap is not None
        else SelectionConstraints(method="top_n", industry_max_weight=0.30)
    )

    cfg = FactorBacktestConfig(
        start_hold_year=int(args.start),
        end_hold_year=int(args.end),
        formation_lag_years=max(1, int(args.lag)),
        top_n=max(5, int(args.top_n)),
        benchmark_symbol=(args.benchmark or None),
        return_mode=str(args.return_mode),
        min_signal_coverage=max(1, int(args.min_cov)),
        close_scale_vnd=float(args.close_scale),
        signal_robustness=robust,
        portfolio_aggregation=agg,
        selection_constraints=selection,
        investability_signal_year=invest_signal,
        transaction_costs=tc_model,
    )

    selected = tuple(DEFAULT_FACTOR_LIBRARY)
    if args.strategies.strip():
        wanted = {s.strip() for s in args.strategies.split(",") if s.strip()}
        selected = tuple([s for s in DEFAULT_FACTOR_LIBRARY if s.id in wanted])
        if not selected:
            raise SystemExit(f"No strategies selected. Available: {[s.id for s in DEFAULT_FACTOR_LIBRARY]}")

    report = run_factor_library_backtest(db_path, cfg, factor_library=selected, include_yearly=(not args.no_yearly))
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("== Factor backtest complete ==")
    print(f"- DB: {db_path}")
    print(f"- Output: {out_path}")
    print(f"- Years: {cfg.start_hold_year}..{cfg.end_hold_year} | Strategies: {', '.join([s.id for s in selected])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
