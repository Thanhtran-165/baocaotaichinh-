# Phase 0: Scope & Outputs Definition
**Vietnamese Financial Analysis Webapp - Analysis Module**

**Version:** 1.0.0
**Date:** 2026-02-15
**Status:** Draft - For Review

---

## Executive Summary

This document defines the scope of financial metrics that CAN and CANNOT be computed from the current database schema, identifies REQUIRED market-based data inputs, and specifies the deliverables for Phase 0.

**Key Findings:**
- **Compute from 3 statements:** 50+ metrics across liquidity, profitability, efficiency, and solvency
- **Require market data:** P/E, P/B, EV/EBITDA, PEG ratios (price, shares outstanding must be provided)
- **Disabled (missing data):** Bank-specific metrics (NIM, NPL, CAR), Insurance-specific (Combined Ratio), Real Estate-specific (NAV, Rental Yield)
- **Critical gap:** No market data (price, shares) in financial statements - must be provided externally

---

## 1. Metrics COMPUTABLE from 3 Financial Statements

### 1.1 Balance Sheet Metrics (Tài sản)
**Source Table:** `balance_sheet`

| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Working Capital** | Current Assets - Current Liabilities | `assets_current`, `liabilities_current` | Vốn lưu động |
| **Net Worth** | Total Equity | `equity_total` | Vốn chủ sở hữu |
| **Total Debt** | Short-term Debt + Long-term Debt | `short_term_debt`, `long_term_debt` | Tổng nợ vay |
| **Debt Structure** | Short-term Debt / Total Debt | `short_term_debt`, `long_term_debt` | Cấu trúc nợ |
| **Equity Ratio** | Total Equity / Total Assets | `equity_total`, `total_assets` | Tỷ lệ vốn chủ |
| **Asset Composition** | Current Assets / Total Assets | `assets_current`, `total_assets` | Cấu trúc tài sản |
| **Cash Position** | Cash & Equivalents / Total Assets | `cash_and_cash_equivalents`, `total_assets` | Tỷ lệ tiền mặt |

### 1.2 Income Statement Metrics (Lợi nhuận)
**Source Table:** `income_statement`

| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Gross Profit** | Revenue - COGS | `revenue`, `cost_of_goods_sold` | Lợi nhuận gộp |
| **Operating Profit (EBIT)** | Gross Profit - Operating Expenses | `gross_profit`, `operating_expenses` | Lợi nhuận thuần |
| **EBITDA** | EBIT + Depreciation & Amortization | `operating_profit`, `depreciation` (proxy: `financial_expense`) | EBITDA |
| **Net Income** | Revenue - All Expenses | `net_income` | Lợi nhuận ròng |
| **Tax Rate** | Corporate Income Tax / Profit Before Tax | `corporate_income_tax`, `profit_before_tax` | Thuế suất thực tế |
| **Interest Burden** | Interest Expense / Revenue | `interest_expense`, `revenue` | Gánh nặng lãi vay |
| **Operating Efficiency** | Operating Expenses / Revenue | `operating_expenses`, `revenue` | Hiệu quả vận hành |

### 1.3 Cash Flow Metrics (Dòng tiền)
**Source Table:** `cash_flow_statement`

| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Free Cash Flow (FCF)** | Operating CF - ABS(CapEx) | `net_cash_from_operating_activities`, `purchase_purchase_fixed_assets` | **CRITICAL: CapEx is negative in DB** |
| **Operating Cash Flow** | Net Cash from Operating Activities | `net_cash_from_operating_activities` | Dòng tiền KD |
| **CapEx Intensity** | ABS(CapEx) / Revenue | `purchase_purchase_fixed_assets`, `revenue` | Đầu tư TSCĐ / Doanh thu |
| **FCF Conversion** | FCF / Net Income | `operating_cash_flow`, `capital_expenditure`, `net_income` | Chất lượng lợi nhuận |
| **Dividend Payout** | Dividends Paid / Net Income | `dividends_paid`, `net_income` | Tỷ lệ trả cổ tức |
| **Cash Generation** | Operating CF / Revenue | `net_cash_from_operating_activities`, `revenue` | Khả năng tạo tiền |

### 1.4 Financial Ratios (Chỉ số tài chính)
**Source Table:** `financial_ratios` (pre-calculated) OR compute from raw statements

#### Liquidity Ratios (Thanh khoản)
| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Current Ratio** | Current Assets / Current Liabilities | `assets_current`, `liabilities_current` | Tỷ lệ thanh toán hiện hành |
| **Quick Ratio** | (Current Assets - Inventory) / Current Liabilities | `assets_current`, `inventory`, `liabilities_current` | Tỷ lệ thanh toán nhanh |
| **Cash Ratio** | Cash / Current Liabilities | `cash_and_cash_equivalents`, `liabilities_current` | Tỷ lệ tiền mặt |

#### Profitability Ratios (Đ sinh lời)
| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Gross Margin** | Gross Profit / Revenue | `gross_profit`, `revenue` | Biên lợi nhuận gộp |
| **Operating Margin** | Operating Profit / Revenue | `operating_profit`, `revenue` | Biên lợi nhuận thuần |
| **Net Margin** | Net Income / Revenue | `net_income`, `revenue` | Biên lợi nhuận ròng |
| **EBITDA Margin** | EBITDA / Revenue | `ebitda` (computed), `revenue` | Biên EBITDA |
| **ROA** | Net Income / Total Assets | `net_income`, `total_assets` | ROA |
| **ROE** | Net Income / Total Equity | `net_income`, `equity_total` | ROE |
| **ROIC** | NOPAT / Invested Capital | `net_income`, `total_debt`, `equity_total` | ROIC |

#### Efficiency Ratios (Hiệu quả)
| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Asset Turnover** | Revenue / Total Assets | `revenue`, `total_assets` | Vòng quay tài sản |
| **Inventory Turnover** | COGS / Average Inventory | `cost_of_goods_sold`, `inventory` | Vòng quay tồn kho |
| **Receivable Turnover** | Revenue / Average Receivables | `revenue`, `accounts_receivable` | Vòng quay phải thu |
| **Payable Turnover** | COGS / Average Payables | `cost_of_goods_sold`, `accounts_payable` | Vòng quay phải trả |
| **Days Sales Outstanding (DSO)** | 365 / Receivable Turnover | Computed above | Số ngày thu tiền |
| **Days Inventory Outstanding (DIO)** | 365 / Inventory Turnover | Computed above | Số ngày tồn kho |
| **Days Payable Outstanding (DPO)** | 365 / Payable Turnover | Computed above | Số ngày trả tiền |
| **Cash Conversion Cycle** | DIO + DSO - DPO | Computed above | Chu kỳ chuyển đổi tiền |

#### Leverage Ratios (Đòn bẩy)
| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Debt-to-Equity** | Total Liabilities / Total Equity | `liabilities_total`, `equity_total` | Đòn bẩy tài chính |
| **Debt-to-Assets** | Total Liabilities / Total Assets | `liabilities_total`, `total_assets` | Tỷ lệ nợ trên tài sản |
| **Interest Coverage** | EBIT / Interest Expense | `operating_profit`, `interest_expense` | Khả năng trả lãi |
| **Long-term Debt to Equity** | Long-term Debt / Total Equity | `long_term_debt`, `equity_total` | Nợ dài hạn / Vốn chủ |
| **Financial Leverage** | Total Assets / Total Equity | `total_assets`, `equity_total` | Đòn bẩy tài chính |

### 1.5 Growth Metrics (Tăng trưởng)
**Requires:** Previous year data (t-1)

| Metric | Formula | Data Required | Notes |
|--------|---------|---------------|-------|
| **Revenue Growth (YoY)** | (Revenue_t - Revenue_t-1) / Revenue_t-1 | Current & previous `revenue` | Tăng trưởng doanh thu |
| **Net Income Growth (YoY)** | (NI_t - NI_t-1) / NI_t-1 | Current & previous `net_income` | Tăng trưởng lợi nhuận |
| **Asset Growth (YoY)** | (Assets_t - Assets_t-1) / Assets_t-1 | Current & previous `total_assets` | Tăng trưởng tài sản |
| **Equity Growth (YoY)** | (Equity_t - Equity_t-1) / Equity_t-1 | Current & previous `equity_total` | Tăng trưởng vốn chủ |
| **CAGR (3-year/5-year)** | (End/Start)^(1/n) - 1 | Multi-year data | Tốc độ tăng trưởng kép |

### 1.6 Quality Metrics (Chất lượng)
**Source:** Derived from combinations above

| Metric | Components | Notes |
|--------|------------|-------|
| **Piotroski F-Score** | ROA, CFO, ROA improvement, CFO>NI, Debt/Assets, etc. | 9-point health score (0-9) |
| **Altman Z-Score** | Working Capital/Assets, Retained Earnings/Assets, EBIT/Assets, etc. | Bankruptcy prediction |
| **Cash Quality** | CFO / Net Income | Quality of earnings (>1 = high quality) |
| **Accruals** | Net Income - CFO | Lower = better quality |
| **Sustainable Growth Rate** | ROE × (1 - Dividend Payout) | g = ROE × b |

---

## 2. Metrics REQUIRE Market Data (EXTERNAL)

### 2.1 Critical Market-Based Metrics
**Data Source:** NOT in financial statements - must be provided via API or market data feed

| Metric | Formula | External Data Required | Notes |
|--------|---------|----------------------|-------|
| **P/E Ratio** | Market Price / EPS | `market_price`, `eps_vnd` | **REQUIRED** - Price to Earnings |
| **P/B Ratio** | Market Price / BVPS | `market_price`, `bvps_vnd` | **REQUIRED** - Price to Book |
| **EV/EBITDA** | Enterprise Value / EBITDA | `market_cap`, `total_debt`, `cash`, `ebitda` | **REQUIRED** - Enterprise Value multiple |
| **PEG Ratio** | P/E / Earnings Growth Rate | `pe_ratio`, `eps_growth_rate` | **REQUIRED** - Price/Earnings-to-Growth |
| **Market Capitalization** | Shares Outstanding × Market Price | `shares_outstanding`, `market_price` | **REQUIRED** - Company size |
| **Enterprise Value** | Market Cap + Total Debt - Cash | `market_cap`, `total_debt`, `cash` | **REQUIRED** - For EV/EBITDA |
| **Dividend Yield** | Annual Dividend / Market Price | `dividend_per_share`, `market_price` | **OPTIONAL** - If dividend data available |

### 2.2 Market Data Requirements
**Minimum Required Fields:**

```python
# Required market data fields (external source)
market_data = {
    "symbol": "VCB",
    "date": "2026-02-15",
    "market_price": 95.5,  # VND per share
    "shares_outstanding": 1234567890,  # Total shares
    "market_cap": 117000000000000,  # VND (117,000 tỷ)
    "eps_vnd": 8500,  # Earnings per share
    "bvps_vnd": 42000,  # Book value per share
}
```

**Data Sources (to be implemented):**
- Stock price API (real-time or EOD)
- Market data provider (Fiin, SSI, VCI, etc.)
- Cached market data in separate table (e.g., `market_data` table)

### 2.3 Impact of Missing Market Data
**If market data is NOT provided:**
- ❌ Cannot calculate P/E, P/B, EV/EBITDA, PEG ratios
- ❌ Cannot perform valuation analysis (overvalued/undervalued)
- ❌ Cannot compare to industry peers on valuation multiples
- ✅ All fundamental metrics (Section 1) still work
- ✅ Quality scores (Piotroski, Altman) still work
- ✅ Growth analysis still works

---

## 3. Metrics DISABLED (Missing Data in DB)

### 3.1 Banking Industry Metrics
**Issue:** Banking-specific fields not in standard balance sheet / income statement

| Metric | Missing Field | Why Disabled |
|--------|---------------|--------------|
| **NIM (Net Interest Margin)** | `interest_income`, `interest_expense` (separate from `financial_expense`) | Banks report differently |
| **NPL Ratio (Non-Performing Loans)** | `non_performing_loans`, `total_loans` | Not in standard schema |
| **LLR (Loan Loss Reserve)** | `loan_loss_reserve`, `provision_credit_losses` | Bank-specific line items |
| **CAR (Capital Adequacy Ratio)** | `tier1_capital`, `risk_weighted_assets` | Regulatory metric |
| **LDR (Loan-to-Deposit Ratio)** | `total_loans`, `customer_deposits` | Not in standard schema |
| **Cost-to-Income** | `operating_expenses`, `operating_income` | Bank-specific income definition |

**Current Solution:**
- Banking analysis exists in `banking_analysis.py` but uses **PROXY** calculations
- Proxies may not be accurate for Vietnamese banks
- Recommendation: Load bank-specific data from specialized tables or APIs

### 3.2 Insurance Industry Metrics
**Issue:** Insurance-specific fields not in standard financial statements

| Metric | Missing Field | Why Disabled |
|--------|---------------|--------------|
| **Combined Ratio** | `claims_paid`, `underwriting_expenses`, `premiums_earned` | Insurance-specific |
| **Loss Ratio** | `incurred_losses`, `premiums_earned` | Not in standard schema |
| **Expense Ratio** | `commission_expenses`, `operating_expenses`, `premiums` | Insurance-specific |
| **Solvency Ratio** | `technical_provisions`, `solvency_margin` | Regulatory metric |
| **Investment Yield** | `investment_income`, `investment_assets` | Partially available (proxy) |

**Current Solution:**
- Insurance analysis exists in `insurance_analysis.py` but uses **PROXY** calculations
- Proxies use COGS + Operating Expenses as claims
- Recommendation: Load insurance-specific data

### 3.3 Real Estate Industry Metrics
**Issue:** Real estate-specific valuation data not available

| Metric | Missing Field | Why Disabled |
|--------|---------------|--------------|
| **NAV per Share** | `net_asset_value`, `shares_outstanding` | Not calculated in DB |
| **Rental Yield** | `rental_income`, `property_valuation` | Not in financial statements |
| **Occupancy Rate** | `occupied_area`, `total_area` | Operational metric |
| **Development Pipeline** | `projects_in_progress`, `completed_projects` | Not in standard schema |
| **Price per SQM** | `property_value`, `total_area` | Market data, not financial |

**Current Solution:**
- Real estate analysis exists in `realestate_analysis.py` but focuses on **general** metrics
- NAV calculation requires property-by-property valuation data
- Recommendation: Load real estate project data separately

### 3.4 Technology Industry Metrics
**Issue:** R&D and employee data often not separately disclosed

| Metric | Missing Field | Why Disabled |
|--------|---------------|--------------|
| **R&D Intensity** | `rd_expenses` (separate from COGS/Admin) | Often bundled in operating expenses |
| **Employee Productivity** | `revenue_per_employee`, `employee_count` | HR data, not financial |
| **Asset-Light Ratio** | `intangible_assets`, `total_assets` | Partially available |
| **Recurring Revenue %** | `recurring_revenue`, `total_revenue` | Not in standard schema |

**Current Solution:**
- Technology analysis exists in `technology_analysis.py` but uses **PROXY** calculations
- Uses operating_expenses as R&D proxy
- Recommendation: Parse footnotes for R&D disclosure

---

## 4. Required Outputs (Deliverables)

### 4.1 Output 1: Data Coverage Report
**File:** `data_coverage_report.md`

**Purpose:** Document which metrics are computable for each stock and identify data gaps

**Acceptance Criteria:**
- [ ] Lists all 3 financial statement tables (balance_sheet, income_statement, cash_flow_statement)
- [ ] For each table, shows:
  - Column count (e.g., "35 columns available")
  - Null percentage per column
  - Sample data quality check (e.g., "95% complete for VCB")
- [ ] Identifies **missing critical fields** by industry:
  - Banking: interest_income, non_performing_loans, etc.
  - Insurance: claims_paid, premiums_earned, etc.
  - Real Estate: net_asset_value, rental_income, etc.
- [ ] Flags **market data dependency**:
  - Shows which stocks have price/shares data available
  - Identifies gaps (e.g., "P/E ratio not computable for 30% of stocks")
- [ ] Provides **data quality score** per stock:
  - Score = (Available Fields / Required Fields) × 100
  - Example: "VCB: 92% (41/45 fields available)"

**Format Example:**
```markdown
# Data Coverage Report

## Summary
- Total Stocks: 1,500
- Stocks with Complete 3 Statements: 1,200 (80%)
- Stocks with Market Data: 900 (60%)
- Average Data Quality Score: 78%

## Table Coverage

### balance_sheet
- Columns: 40
- Average Completeness: 85%
- Most Missing: `non_current_liabilities` (45% null)

### income_statement
- Columns: 30
- Average Completeness: 90%
- Most Missing: `depreciation_amortization` (60% null)

### cash_flow_statement
- Columns: 25
- Average Completeness: 75%
- Most Missing: `dividends_paid` (70% null)

## Industry-Specific Gaps

### Banking (30 stocks)
- Missing: interest_income (90%), non_performing_loans (100%)
- Workaround: Use proxies (low accuracy)

### Insurance (15 stocks)
- Missing: claims_paid (100%), premiums_earned (100%)
- Workaround: Use COGS as proxy (very low accuracy)

## Market Data Availability
- Price data available: 900/1500 (60%)
- Shares outstanding: 900/1500 (60%)
- P/E calculable: 850/1500 (57%)
```

---

### 4.2 Output 2: Data Dictionary (YAML)
**File:** `data_dictionary.yml`

**Purpose:** Machine-readable mapping of all computable metrics with formulas and data sources

**Acceptance Criteria:**
- [ ] YAML format (not markdown)
- [ ] Organized by category:
  - `balance_sheet_metrics`
  - `income_statement_metrics`
  - `cash_flow_metrics`
  - `liquidity_ratios`
  - `profitability_ratios`
  - `efficiency_ratios`
  - `leverage_ratios`
  - `growth_metrics`
  - `quality_metrics`
  - `valuation_metrics` (with external data requirement flag)
- [ ] Each metric includes:
  - `name`: Metric name (Vietnamese + English)
  - `formula`: Calculation formula
  - `data_sources`: Array of DB columns required
  - `unit`: Unit convention (VND, decimal, x, days, %)
  - `category`: Metric category
  - `external_data_required`: boolean (for market-based metrics)
  - `notes`: Special handling (e.g., "CapEx is negative in DB")
- [ ] Includes **column alias mapping**:
  - Maps code variable names to DB column names
  - Example: `total_liabilities` → `liabilities_total`

**Format Example:**
```yaml
# Data Dictionary - Vietnamese Financial Analysis Webapp
# Version: 1.0.0
# Format: YAML (machine-readable)

liquidity_ratios:
  current_ratio:
    name:
      en: "Current Ratio"
      vi: "Tỷ lệ thanh toán hiện hành"
    formula: "current_assets / current_liabilities"
    data_sources:
      - "assets_current"
      - "liabilities_current"
    unit: "x"
    category: "liquidity"
    external_data_required: false
    notes: "Measures short-term liquidity. >1.5x is healthy"

  quick_ratio:
    name:
      en: "Quick Ratio"
      vi: "Tỷ lệ thanh toán nhanh"
    formula: "(current_assets - inventory) / current_liabilities"
    data_sources:
      - "assets_current"
      - "inventory"
      - "liabilities_current"
    unit: "x"
    category: "liquidity"
    external_data_required: false
    notes: "Excludes inventory. >1.0x is healthy"

valuation_metrics:
  pe_ratio:
    name:
      en: "Price-to-Earnings Ratio"
      vi: "P/E Ratio"
    formula: "market_price / eps_vnd"
    data_sources:
      - "market_price"  # EXTERNAL
      - "eps_vnd"
    unit: "x"
    category: "valuation"
    external_data_required: true
    notes: "Market valuation. Lower is better. <10x = undervalued"

  ev_ebitda:
    name:
      en: "EV/EBITDA"
      vi: "Enterprise Value / EBITDA"
    formula: "(market_cap + total_debt - cash) / ebitda"
    data_sources:
      - "market_cap"  # EXTERNAL
      - "liabilities_total"
      - "cash_and_cash_equivalents"
      - "ebitda"  # CALCULATED
    unit: "x"
    category: "valuation"
    external_data_required: true
    notes: "Better for capital-intensive industries. <8x = attractive"

# Column alias mapping
column_aliases:
  total_liabilities:
    - "liabilities_total"  # DB column
  current_liabilities:
    - "liabilities_current"  # DB column
  total_equity:
    - "equity_total"  # DB column
  operating_cash_flow:
    - "net_cash_from_operating_activities"  # DB column
  capital_expenditure:
    - "purchase_purchase_fixed_assets"  # DB column (negative!)
```

---

### 4.3 Output 3: Metric Source Policy
**File:** `metric_source_policy.yml`

**Purpose:** Define rules for metric computation, fallback chains, and data quality thresholds

**Acceptance Criteria:**
- [ ] YAML format
- [ ] Defines **computation priority**:
  1. Use pre-calculated value from `financial_ratios` table if available
  2. Compute from raw financial statements if not in ratios table
  3. Use proxy calculation if primary fields missing
  4. Return `null` if not computable
- [ ] Defines **column alias fallback chains**:
  - Example: `total_liabilities` → try `liabilities_total`, then `total_debt`, then `debt`
- [ ] Defines **data quality rules**:
  - Minimum data completeness threshold (e.g., "Require 80% of fields to compute metric")
  - Null handling policy (e.g., "If numerator or denominator is null, return null")
  - Zero handling policy (e.g., "If denominator is 0, return null, not infinity")
- [ ] Defines **external data dependency rules**:
  - Which metrics require market data
  - Fallback behavior if market data missing
  - Caching strategy for market data
- [ ] Defines **industry-specific overrides**:
  - Banking: Use different formulas
  - Insurance: Use different formulas
  - Real Estate: Use different formulas

**Format Example:**
```yaml
# Metric Source Policy
# Defines computation rules and fallback chains

computation_priority:
  # Priority order for metric calculation
  - source: "financial_ratios_table"
    description: "Use pre-calculated ratio from DB"
    condition: "field exists and is not null"

  - source: "calculate_from_statements"
    description: "Compute from raw financial statements"
    condition: "all required fields available"

  - source: "proxy_calculation"
    description: "Use proxy formula if primary fields missing"
    condition: "proxy fields available"

  - source: "null"
    description: "Cannot compute metric"
    condition: "insufficient data"

column_alias_fallback:
  # Fallback chains for column names
  total_liabilities:
    - "liabilities_total"      # Primary DB column
    - "total_debt"             # Fallback 1
    - "debt"                   # Fallback 2

  operating_profit:
    - "operating_profit"       # Primary
    - "operating_income"       # Fallback
    - "ebit"                   # Fallback

  retained_earnings:
    - "retained_earnings"      # Primary
    - "retained_profit"        # Fallback

data_quality_rules:
  # Rules for data quality validation
  min_completeness: 0.8  # Require 80% of fields

  null_handling:
    policy: "strict"  # Return null if any required field is null
    description: "Do not guess missing values"

  zero_handling:
    denominator:
      policy: "null_if_zero"  # Return null, not infinity
      description: "If denominator is 0, metric cannot be computed"

  negative_handling:
    policy: "allow"  # Allow negative values (e.g., net loss)
    description: "Financial metrics can be negative"

external_data_dependency:
  # Rules for market-based metrics
  require_market_data:
    - "pe_ratio"
    - "pb_ratio"
    - "ev_ebitda"
    - "peg_ratio"
    - "market_cap"
    - "enterprise_value"

  fallback_if_missing:
    policy: "skip_metric"
    description: "Do not compute valuation metrics without market data"
    log_level: "warning"

  caching:
    cache_market_data: true
    ttl_hours: 24  # Cache for 24 hours
    source: "market_price_api"

industry_overrides:
  # Industry-specific computation rules
  banking:
    exclusions:
      - "current_ratio"  # Not applicable for banks
      - "quick_ratio"   # Not applicable for banks
    special_formulas:
      nim:
        formula: "net_interest_income / average_earning_assets"
        use_proxy: true
        proxy_formula: "financial_expense / total_assets"

  insurance:
    exclusions:
      - "inventory_turnover"  # Not applicable
    special_formulas:
      combined_ratio:
        formula: "(claims_paid + expenses) / premiums_earned"
        use_proxy: true
        proxy_formula: "(cogs + operating_expenses) / revenue"

  real_estate:
    special_formulas:
      nav_per_share:
        formula: "net_asset_value / shares_outstanding"
        use_proxy: false
        requires: "property_valuation_data"  # Not available
        status: "disabled"  # Cannot compute

special_calculations:
  # Formulas with special handling
  free_cash_flow:
    formula: "operating_cash_flow - abs(capital_expenditure)"
    note: "CapEx is negative in DB, must use abs()"

  ebitda:
    formula: "operating_profit + depreciation_amortization"
    fallback: "operating_profit + financial_expense"  # If depreciation not available
    note: "Depreciation often bundled in COGS for Vietnamese companies"

  working_capital:
    formula: "current_assets - current_liabilities"
    note: "Positive = good, negative = liquidity concern"
```

---

### 4.4 Output 4: Reconciliation Endpoint Specification
**File:** `reconciliation_endpoint_spec.md`

**Purpose:** Define API endpoint for data reconciliation and quality checks

**Acceptance Criteria:**
- [ ] Specifies endpoint: `GET /api/v1/analysis/reconcile`
- [ ] Defines request parameters:
  - `symbol` (required): Stock ticker
  - `year` (optional): Year to reconcile
  - `quarter` (optional): Quarter to reconcile
  - `metrics` (optional): Comma-separated list of metrics to check
  - `verbose` (optional): Include detailed diagnostics
- [ ] Defines response format:
  - `status`: "ok" | "warning" | "error"
  - `data_coverage`: Percentage of available data
  - `metrics_checked`: Number of metrics validated
  - `metrics_passed`: Number of metrics with valid data
  - `metrics_failed`: Number of metrics with insufficient data
  - `issues`: Array of data quality issues
  - `recommendations`: Array of actionable recommendations
- [ ] Defines error codes:
  - `MISSING_FINANCIAL_STATEMENTS`: One or more tables missing
  - `INSUFFICIENT_DATA`: Cannot compute key metrics
  - `MARKET_DATA_UNAVAILABLE`: Market data required but not available
  - `INCONSISTENT_DATA`: Data integrity issues (e.g., Assets ≠ Liabilities + Equity)
- [ ] Provides example requests/responses
- [ ] Defines performance requirements:
  - Max response time: 500ms
  - Cache strategy: Reconciliation results cached for 1 hour

**Format Example:**
```markdown
# Reconciliation Endpoint Specification

## Endpoint
`GET /api/v1/analysis/reconcile`

## Description
Validates data availability and quality for financial analysis. Checks if all required fields are present to compute specified metrics.

## Request Parameters

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `symbol` | string | Yes | Stock ticker | `VCB` |
| `year` | integer | No | Financial year | `2023` |
| `quarter` | integer | No | Quarter (1-4, or null for yearly) | `null` |
| `metrics` | string | No | Comma-separated metrics to check | `pe_ratio,pb_ratio,roe` |
| `verbose` | boolean | No | Include detailed diagnostics | `true` |

## Response Format

### Success Response (200 OK)

```json
{
  "status": "ok",
  "symbol": "VCB",
  "year": 2023,
  "quarter": null,
  "timestamp": "2026-02-15T10:30:00Z",

  "data_coverage": {
    "balance_sheet": {
      "total_columns": 40,
      "available_columns": 38,
      "coverage_percent": 95.0,
      "missing_columns": ["non_current_liabilities", "provision_credit_loss"]
    },
    "income_statement": {
      "total_columns": 30,
      "available_columns": 28,
      "coverage_percent": 93.3,
      "missing_columns": ["depreciation_amortization"]
    },
    "cash_flow_statement": {
      "total_columns": 25,
      "available_columns": 22,
      "coverage_percent": 88.0,
      "missing_columns": ["dividends_paid", "interest_paid"]
    },
    "financial_ratios": {
      "total_columns": 44,
      "available_columns": 40,
      "coverage_percent": 90.9,
      "missing_columns": ["beta", "ev_to_ebit"]
    },
    "overall_coverage": 91.8
  },

  "metrics_validation": {
    "metrics_checked": 10,
    "metrics_passed": 8,
    "metrics_failed": 2,
    "metrics_skipped": 0,

    "passed_metrics": [
      {
        "name": "current_ratio",
        "status": "ok",
        "value": 1.25,
        "data_sources": ["assets_current", "liabilities_current"],
        "all_fields_available": true
      },
      {
        "name": "roe",
        "status": "ok",
        "value": 0.185,
        "data_sources": ["net_income", "equity_total"],
        "all_fields_available": true
      }
      // ... 6 more passed metrics
    ],

    "failed_metrics": [
      {
        "name": "pe_ratio",
        "status": "error",
        "reason": "MARKET_DATA_UNAVAILABLE",
        "missing_fields": ["market_price"],
        "required_fields": ["market_price", "eps_vnd"],
        "available_fields": ["eps_vnd"]
      },
      {
        "name": "ev_ebitda",
        "status": "error",
        "reason": "INSUFFICIENT_DATA",
        "missing_fields": ["ebitda"],
        "required_fields": ["market_cap", "total_debt", "cash", "ebitda"],
        "available_fields": ["market_cap", "total_debt", "cash"],
        "note": "EBITDA not in DB, must calculate from operating_profit + depreciation"
      }
    ]
  },

  "data_integrity_checks": {
    "balance_sheet_balance": {
      "check": "total_assets = total_liabilities + total_equity",
      "expected": 1500000000000,
      "actual": 1498000000000,
      "difference": 2000000000,
      "percent_diff": 0.13,
      "status": "warning"  # Within 1% tolerance
    },
    "cash_flow_consistency": {
      "check": "net_change_in_cash = cash_ending - cash_beginning",
      "status": "ok",
      "matches": true
    }
  },

  "issues": [
    {
      "severity": "error",
      "code": "MARKET_DATA_UNAVAILABLE",
      "message": "Market price not available for VCB",
      "impact": "Cannot compute P/E, P/B, EV/EBITDA ratios",
      "recommendation": "Load market data from price API"
    },
    {
      "severity": "warning",
      "code": "MISSING_COLUMNS",
      "message": "5 columns missing across tables",
      "impact": "Some metrics cannot be computed",
      "recommendation": "Update data feed to include missing columns"
    }
  ],

  "recommendations": [
    "Load market data (price, shares) to enable valuation metrics",
    "Add depreciation_amortization field to calculate EBITDA",
    "Reconcile balance sheet (0.13% difference between assets and liabilities+equity)"
  ],

  "can_compute_analysis": true,
  "analysis_completeness": 0.80  # 80% of intended analysis is possible
}
```

### Error Response

```json
{
  "status": "error",
  "error_code": "SYMBOL_NOT_FOUND",
  "message": "Stock symbol 'INVALID' not found in database",
  "details": {}
}
```

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `SYMBOL_NOT_FOUND` | 404 | Symbol does not exist in database |
| `MISSING_FINANCIAL_STATEMENTS` | 422 | One or more statement tables missing for symbol/year |
| `INSUFFICIENT_DATA` | 422 | Cannot compute any requested metrics |
| `MARKET_DATA_UNAVAILABLE` | 422 | Market data required but not available |
| `INCONSISTENT_DATA` | 422 | Data integrity issues detected |
| `INTERNAL_ERROR` | 500 | Server error during reconciliation |

## Performance Requirements

- **Max Response Time:** 500ms (p95)
- **Cache Strategy:** Reconciliation results cached for 1 hour
- **Rate Limiting:** 100 requests/minute per user

## Usage Examples

### Example 1: Basic Reconciliation
```bash
GET /api/v1/analysis/reconcile?symbol=VCB&year=2023
```

### Example 2: Check Specific Metrics
```bash
GET /api/v1/analysis/reconcile?symbol=VCB&year=2023&metrics=pe_ratio,roe,debt_to_equity
```

### Example 3: Verbose Output
```bash
GET /api/v1/analysis/reconcile?symbol=VCB&year=2023&verbose=true
```

## Implementation Notes

1. **Cache Key:** `reconcile:{symbol}:{year}:{quarter}`
2. **Cache TTL:** 3600 seconds (1 hour)
3. **Database Query Count:** Max 5 queries (1 per table + 1 for ratios)
4. **Computation:** All metrics should be computed on-demand (not stored)
5. **Logging:** Log all data quality issues for monitoring
```

---

## 5. Data Sources & Dependencies

### 5.1 Database Tables
**Location:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/stock_database/vietnam_stocks.db`

| Table | Purpose | Key Fields | Quality |
|-------|---------|------------|---------|
| `balance_sheet` | Assets, liabilities, equity | 40 columns | 85% complete |
| `income_statement` | Revenue, expenses, profit | 30 columns | 90% complete |
| `cash_flow_statement` | Operating, investing, financing | 25 columns | 75% complete |
| `financial_ratios` | Pre-calculated ratios | 44 columns | 90% complete |
| `stock_price_history` | Historical prices | OHLCV | 60% coverage |
| `company_overview` | Company metadata | shares, industry | 80% coverage |
| `stock_industry` | ICB classification | icb_name3 | 95% coverage |

### 5.2 External Data Requirements
**Not in Database - Must be Provided:**

| Data Field | Current Status | Priority | Source Options |
|------------|----------------|----------|----------------|
| `market_price` | ❌ Not available | HIGH | Price API (Fiin, SSI, VCI) |
| `shares_outstanding` | ⚠️ Partial (80%) | HIGH | Company overview table |
| `eps_vnd` | ✅ Available (in ratios) | - | financial_ratios table |
| `bvps_vnd` | ✅ Available (in ratios) | - | financial_ratios table |
| `dividend_per_share` | ❌ Not available | LOW | Dividend API |

### 5.3 Industry-Specific Data Gaps

| Industry | Missing Critical Fields | Workaround Available | Accuracy |
|----------|------------------------|---------------------|----------|
| **Banking** | interest_income, non_performing_loans, loans_to_customers | Use proxies | LOW |
| **Insurance** | claims_paid, premiums_earned, technical_provisions | Use proxies | LOW |
| **Real Estate** | net_asset_value, rental_income, property_valuation | None | N/A |
| **Technology** | rd_expenses, employee_count | Use operating_expenses proxy | MEDIUM |
| **Manufacturing** | capacity_utilization, production_volume | None | N/A |
| **Retail** | same_store_sales, store_count | None | N/A |

---

## 6. Acceptance Criteria Summary

### Phase 0 Deliverables Checklist

#### Output 1: Data Coverage Report
- [ ] Document all 3 financial statement tables and their column counts
- [ ] Show null percentage per column
- [ ] Identify missing critical fields by industry
- [ ] Flag market data dependency (which stocks have price/shares)
- [ ] Provide data quality score per stock
- [ ] Include examples for top 10 stocks by market cap

#### Output 2: Data Dictionary (YAML)
- [ ] YAML format (not markdown)
- [ ] All 50+ computable metrics documented
- [ ] Each metric includes: name (EN+VI), formula, data_sources, unit, category, external_data_required flag
- [ ] Column alias mapping included
- [ ] Special notes for tricky calculations (e.g., CapEx negative in DB)
- [ ] Valuation metrics clearly marked as requiring external data

#### Output 3: Metric Source Policy
- [ ] YAML format
- [ ] Computation priority defined (table → calculate → proxy → null)
- [ ] Column alias fallback chains defined
- [ ] Data quality rules defined (null, zero, negative handling)
- [ ] External data dependency rules defined
- [ ] Industry-specific overrides included (banking, insurance, real estate)
- [ ] Special calculations documented (FCF, EBITDA, working capital)

#### Output 4: Reconciliation Endpoint Spec
- [ ] Endpoint path and method defined
- [ ] Request parameters documented
- [ ] Response format specified (JSON schema)
- [ ] Error codes defined
- [ ] Example requests/responses provided
- [ ] Performance requirements specified (500ms max)
- [ ] Cache strategy defined

---

## 7. Next Steps (Phase 1+)

Once Phase 0 is complete, proceed with:

### Phase 1: Metric Computation Engine
- Implement metric calculator using rules from `metric_source_policy.yml`
- Load data dictionary and policy YAML files at startup
- Compute all 50+ metrics for any stock/year
- Handle missing data gracefully (return null, not crash)
- Unit tests for each metric calculation

### Phase 2: Market Data Integration
- Design `market_data` table schema
- Build price API client (Fiin/SSI/VCI)
- Cache market data (TTL: 24 hours)
- Enable P/E, P/B, EV/EBITDA calculations
- Market data reconciliation endpoint

### Phase 3: Industry-Specific Enhancements
- Load banking-specific data (NIM, NPL, CAR)
- Load insurance-specific data (Combined Ratio)
- Load real estate-specific data (NAV, rental yield)
- Remove proxy calculations with real data
- Industry-specific scoring models

### Phase 4: API & Integration
- Build `/api/v1/analysis/reconcile` endpoint
- Build `/api/v1/analysis/compute` endpoint
- Build `/api/v1/analysis/benchmark` endpoint (industry comparison)
- Integrate with webapp frontend
- Performance optimization (caching, indexing)

---

## 8. Appendix: Quick Reference

### Column Name Mappings (Critical)
```python
# Use these mappings in code
total_assets = balance_sheet.get('total_assets')
total_liabilities = balance_sheet.get('liabilities_total')  # NOT 'total_liabilities'
current_liabilities = balance_sheet.get('liabilities_current')  # NOT 'current_liabilities'
total_equity = balance_sheet.get('equity_total')  # NOT 'total_equity'
current_assets = balance_sheet.get('assets_current')  # NOT 'current_assets'

operating_cash_flow = cash_flow.get('net_cash_from_operating_activities')
capital_expenditure = cash_flow.get('purchase_purchase_fixed_assets')  # NEGATIVE in DB!
```

### Unit Conventions
```python
# Raw values from DB
VND_values = [1000000000000, 2000000000]  # In VND
decimal_ratios = [0.20, 0.15]  # 20%, 15%
x_multiples = [1.5, 10.0]  # 1.5x, 10x
days_values = [45, 60]  # Days

# Display conversions
billions = value / 1_000_000_000
percent = decimal * 100
```

### Special Formulas
```python
# Free Cash Flow (CRITICAL: CapEx is negative)
fcf = operating_cash_flow - abs(capital_expenditure)

# EBITDA (depreciation often missing)
ebitda = operating_profit + depreciation  # If available
ebitda_proxy = operating_profit + financial_expense  # Fallback

# Working Capital
working_capital = current_assets - current_liabilities

# Invested Capital (for ROIC)
invested_capital = total_debt + total_equity - cash
```

---

**Document Status:** DRAFT - Ready for Review
**Last Updated:** 2026-02-15
**Maintainer:** Core Analysis Team
**Next Review:** After Phase 0 completion
