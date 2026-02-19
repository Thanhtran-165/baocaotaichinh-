# Academic Review (From Scratch) — Quarterly Financials + Historical Prices

**Project:** Vietnamese Financial Analysis Webapp  
**Scope reviewed:** `webapp/analysis/` + API/JS surfaces that consume analysis outputs  
**DB observed:** `vietnam_stocks.db` (fill in progress)  
**As-of scan date:** 2026-02-17  

---

## 0) Executive Summary (strict academic lens)

### What’s already strong (academic positives)
- **Data contract + unit conventions** exist and are used in critical paths (alias mapping, safe calculation, sign conventions for CapEx/FCF).
- **Deterministic annual selection** exists to mitigate a real DB issue: statement tables contain many duplicated rows where `quarter IS NULL`. This protects core models (Altman, Piotroski, CAGR, reconciliation) from period-mismatch.
- **Percentile methodology** is clearly defined (type‑7 linear interpolation) and consistently used in benchmark-related logic.
- **Risk formulas** (beta alignment, VaR confidence mapping, Sharpe consistency with log returns) are implemented with explicit status contracts (`OK` / `PENDING_*`) and deterministic `as_of` from DB.
- **TTM fundamentals** are now computable for tickers with quarterly statements via a dedicated endpoint (TTM sums, YoY growth, TTM ROE/ROA proxy).

### The biggest “from scratch” academic gap (with quarterly + price now material)
**Period semantics must be enforced end-to-end.**  
Quarterly ratios and quarterly statements now exist at meaningful coverage, but:
- Most “core” analysis remains **annual-only** (Altman/Piotroski/industry modules).
- `financial_ratios` quarterly rows mix **TTM-like** metrics (e.g., P/E) with **quarter-only** metrics (e.g., EPS) under the same `(year, quarter)` row — requires explicit dictionary + validity rules to avoid period-wrong comparisons.

### What to do next (high ROI, within data limits)
1) **Finalize period contracts** (`ANNUAL`, `QUARTER`, `TTM`) and expose them everywhere (API responses + charts).  
2) **Quarterly/TTM fundamentals**: ship TTM engine for statements (where coverage exists) + clear fallbacks.  
3) **Price-risk upgrades**: add tail/downside metrics (ES/CVaR, Sortino, Calmar) and make as-of deterministic from DB max date.  
4) **Make comparisons investment-useful**: peer set by industry+size+liquidity; multi-year median + stability; validity filters (P/E<=0, equity<=0, etc).

---

## 1) Data Inventory & Coverage (evidence-based)

### 1.1 Statement tables (income/balance/cashflow)
Observed quarterly coverage is now **material** (still smaller than ratios, but usable for TTM on large-cap coverage):
- `income_statement`: `quarter IS NOT NULL` rows ≈ **8,636**, years **2007–2025**, about **~170–184 symbols** per quarter-year (≈ **242** symbols total with any quarterly IS).
- `balance_sheet`: `quarter IS NOT NULL` rows ≈ **8,636**, years **2007–2025**, about **~170–184 symbols** per quarter-year (≈ **242** symbols total with any quarterly BS).
- `cash_flow_statement`: `quarter IS NOT NULL` rows ≈ **8,560**, years **2008–2025**, about **~168–183 symbols** per quarter-year (≈ **240** symbols total with any quarterly CF).

**Critical DB issue remains:** very large number of duplicated “annual candidate rows” where `quarter IS NULL`:
- duplicate groups (`symbol, year`) with multiple `quarter IS NULL` rows: **~14,000+** per statement table.

Implication: for statement-based analysis, continue using deterministic selection for annual. For quarterly analysis, use `quarter IS NOT NULL` only.

### 1.2 `financial_ratios` (key enabler for quarterly research)
Quarterly coverage is **broad**:
- `financial_ratios`: `quarter IS NOT NULL` rows ≈ **53,883**, years **2006–2025**, roughly **~1,100+ symbols** per quarter-year.

**Potential semantics hazard:** some metrics in quarterly rows behave like **TTM** (e.g., P/E for Q4 close to annual), while some are **quarter-only** (e.g., EPS sums close to annual). This must be explicitly documented and enforced in comparisons/charts.

### 1.3 `stock_price_history` (historical prices)
Coverage is strong:
- ~**4,855,431** rows, **1,715** symbols.
- `time` is **YYYY-MM-DD string**, not epoch.
- date range **2004-08-18 → 2026-02-13**
- **No** duplicate `(symbol, time)` groups observed.
- VNINDEX exists: **2,082** rows, **2017-08-24 → 2025-12-23**

Implication: price-based risk/return studies are feasible for most tickers.

---

## 2) Period Semantics — Required to make new data academically usable

### 2.1 Canonical period types
Define and enforce these **across all outputs**:
- **ANNUAL (FY):** full year figures and year-end balance sheet snapshot.
- **QUARTER:** single-quarter flows (IS/CF) and quarter-end balance sheet snapshot.
- **TTM (LTM):** trailing 4 quarters for flows; snapshot uses latest quarter end.

### 2.2 What the DB currently implies
- Statement quarterly rows are clean (`quarter IS NOT NULL`, no duplicates).
- Statement annual rows are not clean (many duplicated `quarter IS NULL`), so any annual use must be “selected”.
- `financial_ratios` quarterly rows likely contain a mixture:
  - snapshot ratios (liquidity/leverage) at quarter end,
  - TTM ratios (ROE/ROA and valuation multiples),
  - quarter-only metrics (EPS, some margins).

### 2.3 Concrete academic requirement
Every metric displayed must carry:
- `period_type` (ANNUAL/QUARTER/TTM),
- `as_of` (year+quarter or year),
- and `definition_source` (computed vs provided, and if provided: expected semantics).

Without this, adding quarterly/price analyses risks “true but irrelevant” or “numerically correct but period-wrong” outputs.

---

## 3) Strict Review — Formulas & Methods (what to keep, what to revise)

### 3.1 Formulas that are correct / acceptable under current data constraints
- **FCF**: treat CapEx sign consistently (`FCF = OCF − |CapEx|`) given DB convention that CapEx is often negative.
- **VaR historical**: VaR confidence mapping and percentile interpolation type‑7.
- **Beta**: date intersection alignment + covariance/variance formula.
- **Percentiles/benchmarks**: median/p25/p75 using type‑7 interpolation.

### 3.2 Formulas that should be upgraded now that quarterly exists
1) **ROE/ROA using average balance sheet**  
Academic standard uses average equity/assets. With quarterly:
   - Annual: `avg_equity = (Equity_FY + Equity_prevFY)/2`
   - TTM: average across quarter-end equity/assets if available.
   - If missing: fall back to year-end but label as proxy.

2) **Growth metrics beyond CAGR**  
Add quarterly:
   - YoY quarterly growth: `Q_t / Q_{t-4} − 1`
   - QoQ growth (with seasonality warning): `Q_t / Q_{t-1} − 1`
   - TTM growth: `TTM_t / TTM_{t-4} − 1`

3) **Early-warning trend detection** (methodology mismatch fix)  
Modules currently describe “3 quý” but often query annual.
   - Upgrade to use `financial_ratios` quarterly series (broad coverage):
     - ROE trend over last 3–4 quarters
     - D/E trend
     - liquidity trend
     - margin compression trend

### 3.3 Methods to avoid / keep disabled (data-limited)
- Bank/insurance-specific metrics requiring loans/deposits/NPL/premiums should remain **disabled or clearly labeled “proxy”** unless new tables are added.
- CCC components that require accounts payable cannot be computed from statements (no AP column), so keep CCC from provided ratios and avoid pretending it’s computed.

---

## 4) New Academic Analyses Enabled by Quarterly + Price (within current DB)

### 4.1 Quarterly/TTM Fundamentals (high value, moderate complexity)
- **TTM revenue/profit/FCF trends** for symbols with full quarterly statements; otherwise degrade to annual.
- **Seasonality profile**: quarter contribution and volatility (std/IQR) by metric.
- **Earnings quality (Sloan accruals proxy):**
  - `accruals = (NI − CFO) / avg_total_assets`
  - plus quarterly stability: CFO/NI dispersion.

### 4.2 Price-based risk/return enhancements (high value, low data risk)
- **Expected Shortfall (CVaR)** alongside VaR for tail risk.
- **Sortino ratio** (downside deviation) in addition to Sharpe.
- **Rolling volatility / rolling beta** (e.g., 63d, 252d windows) to show non-stationarity.
- **Calmar ratio** (return / max drawdown) for long-horizon risk-adjusted return.

### 4.3 Fundamental ↔ Price “Investment Practicality” (academic + practical)
Using quarterly ratios + prices, add diagnostics like:
- **Valuation percentile over time** (P/E, P/B history on quarterly points) and show “cheap vs expensive” relative to itself.
- **Quality vs valuation scatter** in peer set (e.g., ROE vs P/B; margin vs P/E) with filters by industry/size/liquidity.
- **Divergence flags**:
  - Price up strongly but ROE/margins down over last 4 quarters → “multiple expansion risk”.
  - Fundamentals improving but price lagging → “potential re-rating”.

### 4.4 Research/Evaluation layer (optional but academically strong)
Backtest predictive power (lightweight, within DB):
- For each quarter-end:
  - compute factor buckets (Value: low P/B, Quality: high ROE, Momentum: 12–1 return),
  - compute forward returns (next 3m/6m/12m),
  - report hit-rate / spread (top minus bottom).
This turns the project from “display metrics” into “evidence-based investing research”.

---

## 5) Visualization Review (what must change with quarterly/price)

### 5.1 Required chart metadata (non-negotiable academically)
Each chart should show:
- Period type (Annual/Quarter/TTM)
- Unit (decimal vs %; VND vs billions)
- Sample size (`peer_count`) for benchmarks
- Missing handling (gaps, not zeros)
- Outlier handling (winsorize/trim if used)

### 5.2 Recommended new charts
- **Quarterly seasonality bar** (Q1–Q4 stacked or grouped) for revenue/profit.
- **Rolling TTM line** (smooth trend) vs annual points.
- **Peer distribution (boxplot)** + company marker (more academic than “avg line”).
- **Quality–Value scatter** + labels for outliers (investment useful and academically defensible).

---

## 6) Concrete “Add / Remove” Recommendations (based on data limits)

### Add (safe within data)
- Quarterly trend engine based on `financial_ratios` (broad coverage).
- TTM computation module for symbols with sufficient statement quarter coverage.
- Tail risk metrics (ES, Sortino, rolling beta/vol).
- Dividend yield (only if events coverage is confirmed; otherwise keep as optional).

### Keep but label clearly (proxy)
- Altman X4 uses MarketCap/TotalLiabilities (proxy for book debt).
- D/E validity uses BVPS>0 or equity>0 proxy.

### Remove/disable (until data exists)
- Banking/insurance operational ratios needing non-existent columns.
- Any “peer avg flat line” claim if only 1 year is used (must be time series to be meaningful).

---

## 7) Implementation Roadmap (for engineering)

### P0 (correctness + period contracts)
1) Add `period_type` + `as_of_period` to API outputs for all analysis blocks and chart endpoints.
2) Fix early-warning to use quarterly data when available; annual fallback with correct wording.
3) Update data dictionary to explicitly state which `financial_ratios` metrics are TTM vs quarter-only (empirically validate).

### P1 (quarterly/TTM analytics)
1) TTM engine (sum last 4 quarters) for IS/CF when quarter series complete.
2) Quarterly seasonality + YoY/QoQ growth.
3) Average-assets/equity improvements for ROA/ROE (quarter-aware).

### P2 (price + fundamental integration)
1) Tail risk metrics (ES, Sortino, rolling windows).
2) Practical comparison scorecard (Quality/Value/Growth/Risk) with peer selection by industry+size+liquidity.
3) Scatter + distribution charts (boxplot) for peer comparisons.

### P3 (evaluation/backtest – optional research mode)
1) Factor bucket backtests (quarterly rebalance).
2) Report spreads, robustness checks, and coverage constraints.

---

## 8) Acceptance Criteria (academic “done” definition)
- No chart/metric mixes period types silently.
- Quarterly-aware modules clearly show coverage and fallbacks.
- Peer benchmarks report sample sizes and validity filters.
- New analyses have explicit formulas and limitations documented.
- A minimal evaluation/backtest exists for at least one score/signal (even if “research mode” only).
