#!/usr/bin/env python3
"""
Robustness/Sensitivity Suite (P2+): run parameter sweeps under the same local DB snapshot.

Purpose (academic):
  - Show stability of results across reasonable research choices:
      * formation lag (hold_year-1 vs hold_year-2)
      * investability constraints (min ADTV)
      * signal robustness (winsorize / MAD-clip)
      * portfolio aggregation (mean vs trimmed mean)
      * transaction costs
      * industry concentration control (industry cap)

Outputs:
  - JSON: list of runs + metrics
  - Markdown: stability summary for quick reading
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd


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
    prepare_factor_backtest_data,
    run_factor_library_backtest_prepared,
)


def _quantiles(values: List[float], qs: List[float]) -> Dict[str, Optional[float]]:
    s = pd.Series(values, dtype="float64").dropna()
    if s.empty:
        return {f"p{int(q*100)}": None for q in qs}
    out: Dict[str, Optional[float]] = {}
    for q in qs:
        out[f"p{int(q*100)}"] = float(s.quantile(q))
    return out


def _render_table(rows: List[Dict[str, Any]], cols: List[str]) -> str:
    if not rows:
        return "_(no rows)_"
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    lines = [header, sep]
    for r in rows:
        lines.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Robustness/Sensitivity suite for factor backtests (no external data).")
    parser.add_argument("--db", dest="db_path", default=None, help="SQLite DB path (defaults to VIETNAM_STOCK_DB_PATH or project vietnam_stocks.db)")
    parser.add_argument("--start", dest="start", type=int, required=True, help="Start holding year")
    parser.add_argument("--end", dest="end", type=int, required=True, help="End holding year (inclusive)")
    parser.add_argument("--strategy", dest="strategy", default="quality_value", help="Factor id (default: quality_value)")
    parser.add_argument("--benchmark", dest="benchmark", default="VNINDEX", help="Benchmark symbol (default: VNINDEX; set empty to disable)")
    parser.add_argument("--close-scale-vnd", dest="close_scale", type=float, default=1000.0, help="Convert close -> VND (default: 1000)")
    parser.add_argument("--preset", dest="preset", default="small", choices=["small", "medium"], help="Grid size preset (default: small)")
    parser.add_argument("--output-md", dest="out_md", required=True, help="Output Markdown report path")
    parser.add_argument("--output-json", dest="out_json", default="", help="Output JSON path (optional)")
    args = parser.parse_args()

    db_path = Path(args.db_path).expanduser().resolve() if args.db_path else default_db_path()
    out_md = Path(args.out_md).expanduser().resolve()
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json = Path(args.out_json).expanduser().resolve() if args.out_json else None
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)

    strategy_id = str(args.strategy).strip()
    specs = {s.id: s for s in DEFAULT_FACTOR_LIBRARY}
    if strategy_id not in specs:
        raise SystemExit(f"Unknown strategy '{strategy_id}'. Available: {sorted(specs.keys())}")

    benchmark = (args.benchmark or None)

    # Grid presets (kept intentionally small to avoid long runtimes).
    if args.preset == "small":
        grid = {
            "top_n": [20, 30],
            "formation_lag_years": [1, 2],
            "min_cov": [2, 3],
            "min_adtv_vnd": [None, 200_000_000.0],
            "robust_method": ["none", "winsorize"],
            "agg_method": ["mean", "trimmed_mean"],
            "tc_bps": [0.0, 10.0],
            "industry_cap": [None, 0.30],
        }
    else:  # medium
        grid = {
            "top_n": [20, 30, 50],
            "formation_lag_years": [1, 2],
            "min_cov": [2, 3, 4],
            "min_adtv_vnd": [None, 200_000_000.0, 500_000_000.0],
            "robust_method": ["none", "winsorize", "mad_clip"],
            "agg_method": ["mean", "median", "trimmed_mean"],
            "tc_bps": [0.0, 10.0, 20.0],
            "industry_cap": [None, 0.30],
        }

    max_lag = max(int(x) for x in grid["formation_lag_years"])
    prepared = prepare_factor_backtest_data(
        db_path,
        start_hold_year=int(args.start),
        end_hold_year=int(args.end),
        close_scale_vnd=float(args.close_scale),
        benchmark_symbol=benchmark,
        max_formation_lag_years=max_lag,
    )

    runs: List[Dict[str, Any]] = []

    def add_run(rec: Dict[str, Any]) -> None:
        runs.append(rec)

    # Cartesian product (small/medium only)
    for top_n in grid["top_n"]:
        for lag in grid["formation_lag_years"]:
            for min_cov in grid["min_cov"]:
                for min_adtv in grid["min_adtv_vnd"]:
                    for robust_method in grid["robust_method"]:
                        for agg_method in grid["agg_method"]:
                            for tc_bps in grid["tc_bps"]:
                                for cap in grid["industry_cap"]:
                                    invest_signal = InvestabilityFilters(
                                        min_trading_days=120,
                                        max_start_gap_days=10,
                                        max_end_gap_days=10,
                                        min_avg_dollar_volume_vnd=(float(min_adtv) if min_adtv is not None else None),
                                        max_zero_volume_frac=0.05,
                                        max_stale_close_frac=0.20,
                                    )

                                    cfg = FactorBacktestConfig(
                                        start_hold_year=int(args.start),
                                        end_hold_year=int(args.end),
                                        formation_lag_years=int(lag),
                                        top_n=int(top_n),
                                        benchmark_symbol=benchmark,
                                        return_mode="total_return_cash_div",
                                        min_signal_coverage=int(min_cov),
                                        close_scale_vnd=float(args.close_scale),
                                        signal_robustness=SignalRobustness(method=str(robust_method), winsorize_pct=1.0, mad_z=6.0),
                                        portfolio_aggregation=PortfolioAggregation(method=str(agg_method), trimmed_mean_pct=0.10),
                                        selection_constraints=(
                                            SelectionConstraints(method="industry_cap", industry_max_weight=float(cap))
                                            if cap is not None
                                            else SelectionConstraints(method="top_n", industry_max_weight=0.30)
                                        ),
                                        investability_signal_year=invest_signal,
                                        transaction_costs=TransactionCostModel(enabled=bool(tc_bps and tc_bps > 0), cost_bps_per_side=float(tc_bps)),
                                        min_universe_for_ic=50,
                                    )

                                    report = run_factor_library_backtest_prepared(
                                        prepared,
                                        cfg,
                                        factor_library=(specs[strategy_id],),
                                        include_yearly=False,
                                    )
                                    strat = report["strategies"][strategy_id]
                                    summ = strat.get("summary", {})

                                    net = summ.get("net", {}) or {}
                                    ic = summ.get("ic", {}) or {}
                                    active = ((summ.get("active_vs_benchmark", {}) or {}).get("net", {}) or {})

                                    net_cagr = net.get("cagr")
                                    net_sharpe = net.get("sharpe")
                                    ic_mean = ic.get("ic_mean")
                                    ir = active.get("information_ratio")

                                    passed = (net_cagr is not None and net_cagr > 0) and (ic_mean is not None and ic_mean > 0)

                                    add_run(
                                        {
                                            "strategy": strategy_id,
                                            "params": {
                                                "top_n": int(top_n),
                                                "formation_lag_years": int(lag),
                                                "min_signal_coverage": int(min_cov),
                                                "min_adtv_vnd": (float(min_adtv) if min_adtv is not None else None),
                                                "robust_method": str(robust_method),
                                                "agg_method": str(agg_method),
                                                "tc_bps": float(tc_bps),
                                                "industry_cap": (float(cap) if cap is not None else None),
                                            },
                                            "metrics": {
                                                "net_cagr": net_cagr,
                                                "net_sharpe": net_sharpe,
                                                "ic_mean": ic_mean,
                                                "active_ir": ir,
                                            },
                                            "pass": bool(passed),
                                        }
                                    )

    df = pd.DataFrame(runs)
    metrics_df = pd.json_normalize(runs)

    net_cagr_vals = [r["metrics"]["net_cagr"] for r in runs if r.get("metrics", {}).get("net_cagr") is not None]
    net_sharpe_vals = [r["metrics"]["net_sharpe"] for r in runs if r.get("metrics", {}).get("net_sharpe") is not None]
    ic_mean_vals = [r["metrics"]["ic_mean"] for r in runs if r.get("metrics", {}).get("ic_mean") is not None]

    pass_rate = float(pd.Series([r["pass"] for r in runs], dtype="float64").mean()) if runs else 0.0

    # Best/worst configs by net CAGR
    ranked = sorted([r for r in runs if r["metrics"]["net_cagr"] is not None], key=lambda r: float(r["metrics"]["net_cagr"]), reverse=True)
    top5 = ranked[:5]
    bot5 = ranked[-5:][::-1] if ranked else []

    top5_rows = [
        {
            "net_cagr": round(float(r["metrics"]["net_cagr"]), 4),
            "net_sharpe": (round(float(r["metrics"]["net_sharpe"]), 3) if r["metrics"]["net_sharpe"] is not None else None),
            "ic_mean": (round(float(r["metrics"]["ic_mean"]), 3) if r["metrics"]["ic_mean"] is not None else None),
            **r["params"],
        }
        for r in top5
    ]
    bot5_rows = [
        {
            "net_cagr": round(float(r["metrics"]["net_cagr"]), 4),
            "net_sharpe": (round(float(r["metrics"]["net_sharpe"]), 3) if r["metrics"]["net_sharpe"] is not None else None),
            "ic_mean": (round(float(r["metrics"]["ic_mean"]), 3) if r["metrics"]["ic_mean"] is not None else None),
            **r["params"],
        }
        for r in bot5
    ]

    # Sensitivity grouping (median net CAGR)
    def group_median(param: str) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for val, g in metrics_df.groupby(f"params.{param}", dropna=False):
            c = pd.to_numeric(g["metrics.net_cagr"], errors="coerce").dropna()
            if c.empty:
                continue
            rows.append({"param": param, "value": val, "runs": int(len(g)), "median_net_cagr": float(c.median())})
        rows = sorted(rows, key=lambda r: r["median_net_cagr"], reverse=True)
        return rows[:12]

    sens_tables = []
    for p in ["formation_lag_years", "top_n", "min_adtv_vnd", "robust_method", "agg_method", "tc_bps", "industry_cap", "min_signal_coverage"]:
        sens_tables.append((p, group_median(p)))

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    md = []
    md.append(f"# Robustness/Sensitivity Report — {now}")
    md.append("")
    md.append(f"- Strategy: **{strategy_id}**")
    md.append(f"- DB: `{db_path}`")
    md.append(f"- Holding years: **{args.start}–{args.end}**")
    md.append(f"- Preset: **{args.preset}** (runs={len(runs)}, pass_rate={pass_rate:.2%})")
    md.append("")
    md.append("## Distribution (Net)")
    md.append("")
    md.append(f"- net_cagr quantiles: {_quantiles(net_cagr_vals, [0.1, 0.25, 0.5, 0.75, 0.9])}")
    md.append(f"- net_sharpe quantiles: {_quantiles(net_sharpe_vals, [0.1, 0.25, 0.5, 0.75, 0.9])}")
    md.append(f"- ic_mean quantiles: {_quantiles(ic_mean_vals, [0.1, 0.25, 0.5, 0.75, 0.9])}")
    md.append("")
    md.append("## Top 5 configs (by net CAGR)")
    md.append("")
    md.append(_render_table(top5_rows, ["net_cagr", "net_sharpe", "ic_mean", "top_n", "formation_lag_years", "min_adtv_vnd", "robust_method", "agg_method", "tc_bps", "industry_cap", "min_signal_coverage"]))
    md.append("")
    md.append("## Bottom 5 configs (by net CAGR)")
    md.append("")
    md.append(_render_table(bot5_rows, ["net_cagr", "net_sharpe", "ic_mean", "top_n", "formation_lag_years", "min_adtv_vnd", "robust_method", "agg_method", "tc_bps", "industry_cap", "min_signal_coverage"]))
    md.append("")
    md.append("## Sensitivity (median net CAGR by parameter)")
    md.append("")
    for p, rows in sens_tables:
        md.append(f"### {p}")
        md.append("")
        md.append(_render_table(rows, ["value", "runs", "median_net_cagr"]))
        md.append("")

    out_md.write_text("\n".join(md).strip() + "\n", encoding="utf-8")
    if out_json:
        out_json.write_text(json.dumps({"runs": runs}, ensure_ascii=False, indent=2), encoding="utf-8")

    print("== Robustness suite complete ==")
    print(f"- Markdown: {out_md}")
    if out_json:
        print(f"- JSON: {out_json}")
    print(f"- Runs: {len(runs)} | Pass rate: {pass_rate:.2%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

