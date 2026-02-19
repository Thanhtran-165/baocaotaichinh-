# Metric Source Policy - Implementation Report

**Date:** 2026-02-15
**Phase:** Phase 3 - Metric Source Policy
**Status:** COMPLETED

---

## Executive Summary

Created comprehensive metric source policy defining data strategy for **45 financial metrics** across the Vietnamese financial analysis webapp. The policy addresses the critical question: *Should we trust pre-computed values from the database or recalculate from raw financial statements?*

### Key Findings

| Category | Count | Decision Logic |
|----------|-------|----------------|
| **COMPUTED** | 15 | Always recalculate from statements for accuracy & audit trail |
| **PROVIDED** | 12 | Must use DB value (market-based or complex calculations) |
| **HYBRID** | 8 | Try computed first, fallback to DB with tolerance checks |
| **DISABLED** | 14 | Missing required inputs in Vietnamese DB schema |

---

## 1. COMPUTED Metrics (15)

**Policy:** Always calculate from raw financial statements. Do NOT use `financial_ratios` table.

### Rationale
- **Audit Trail:** Full traceability to source data
- **Consistency:** Use same formula across all analyses
- **Accuracy:** Avoid errors from outdated pre-computed values
- **Transparency:** Clear calculation logic for users

### Metrics List

#### Profitability Metrics (4)
1. **gross_margin** = `gross_profit / revenue`
   - Input: `income_statement.gross_profit`, `income_statement.revenue`
   - Valid: `revenue > 0`

2. **operating_margin** = `operating_profit / revenue`
   - Input: `income_statement.operating_profit`, `income_statement.revenue`
   - Valid: `revenue > 0`

3. **net_margin** = `net_profit / revenue`
   - Input: `income_statement.net_profit`, `income_statement.revenue`
   - Valid: `revenue > 0`

4. **fcf_margin** = `(ocf - capex) / revenue`
   - Input: `cash_flow_statement.net_cash_from_operating_activities`,
           `cash_flow_statement.purchase_purchase_fixed_assets`,
           `income_statement.revenue`
   - **Not in DB** - critical for FCF valuation models

#### Liquidity Metrics (2)
5. **current_ratio** = `asset_current / liabilities_current`
   - Input: `balance_sheet.asset_current`, `balance_sheet.liabilities_current`
   - Valid: `liabilities_current > 0`

6. **quick_ratio** = `(asset_current - inventory) / liabilities_current`
   - Input: `balance_sheet.asset_current`, `balance_sheet.inventory`,
           `balance_sheet.liabilities_current`
   - Valid: `liabilities_current > 0`

#### Leverage Metrics (1)
7. **debt_to_equity** = `liabilities_total / equity_total`
   - Input: `balance_sheet.liabilities_total`, `balance_sheet.equity_total`
   - Valid: `equity_total > 0`

#### Efficiency Metrics (2)
8. **asset_turnover** = `revenue / total_assets`
   - Input: `income_statement.revenue`, `balance_sheet.total_assets`
   - Valid: `total_assets > 0`

9. **ocf_to_sales** = `ocf / revenue`
   - Input: `cash_flow_statement.net_cash_from_operating_activities`,
           `income_statement.revenue`
   - Valid: `revenue > 0`
   - **Not in DB** - cash quality metric

#### Working Capital Metrics (1)
10. **working_capital** = `asset_current - liabilities_current`
    - Input: `balance_sheet.asset_current`, `balance_sheet.liabilities_current`
    - **Not in DB** - absolute value (billions VND)

#### Additional Computed (5)
11. **ebit_margin** = `operating_profit / revenue`
12. **financial_leverage** = `total_assets / equity_total`
13. **cost_to_income** (Banking) = `operating_expenses / (financial_income - financial_expense + operating_expenses)`
14. **receivables_turnover** = `revenue / accounts_receivable`
15. **dividend_payout_ratio** = `dividends_paid / net_profit`

---

## 2. PROVIDED Metrics (12)

**Policy:** MUST use pre-computed value from `financial_ratios` table. Cannot calculate from statements.

### Rationale
- **Market Data Dependence:** Requires current stock price (not in statements)
- **Complex Calculations:** Multi-step formulas requiring specialized data
- **External Data:** Needs market cap, beta, historical prices
- **Standard Definitions:** Industry-standard calculations best left to data provider

### Market-Based Valuation (4)
1. **pe_ratio** (`price_to_earnings`)
   - Valid: `eps > 0` (P/E meaningless with negative earnings)
   - **Reason:** Requires market price

2. **pb_ratio** (`price_to_book`)
   - **Reason:** Requires market price

3. **ev_ebitda** (`ev_to_ebitda`)
   - **Reason:** Requires enterprise value = market cap + debt - cash

4. **ps_ratio** (`price_to_sales`)
   - **Reason:** Requires market price

### Market Data (2)
5. **beta**
   - **Reason:** Calculated from price history correlations
   - **Not in statements** - requires historical price data

6. **dividend_yield**
   - **Reason:** Requires dividend history + current market price
   - **Not in statements** - market price dependent

### Complex Calculations (4)
7. **roic** (Return on Invested Capital)
   - **Reason:** Complex invested capital definition variations
   - **Provider expertise needed**

8. **cash_ratio**
   - **Reason:** Standard calculation provided by data vendor
   - **Can compute if needed** but DB provides consistent value

9. **days_sales_outstanding** (DSO)
   - **Reason:** Requires average receivables calculation
   - **DB provides standard calculation**

10. **days_inventory_outstanding** (DIO)
    - **Reason:** Requires average inventory calculation
    - **DB provides standard calculation**

### Cash Cycle (1)
11. **days_payable_outstanding** (DPO)
    - **Reason:** Requires average payables calculation
    - **DB provides standard calculation**

12. **cash_conversion_cycle** (CCC)
    - Formula: `DSO + DIO - DPO`
    - **Reason:** DB provides consistent calculation across components

---

## 3. HYBRID Metrics (8)

**Policy:** Try computed first, fallback to DB value with tolerance checks.

### Rationale
- **Preferred:** Computed for audit trail and consistency
- **Fallback:** DB value may use average vs year-end, or different definition
- **Validation:** Tolerance check flags data quality issues

### Metrics with Tolerance Rules

#### ROE (Return on Equity)
```yaml
priority: ["computed", "provided"]
formula: "net_profit / equity_total"
fallback: "financial_ratios.roe"
tolerance: 0.05  # 5% absolute percentage points
```
- **Why Hybrid:** DB may use average equity, we compute year-end
- **Tolerance:** Accounts for timing differences

#### ROA (Return on Assets)
```yaml
priority: ["computed", "provided"]
formula: "net_profit / total_assets"
fallback: "financial_ratios.roa"
tolerance: 0.03  # 3% absolute percentage points
```
- **Why Hybrid:** DB may use average assets
- **Tolerance:** 3% accounts for average vs year-end

#### Interest Coverage
```yaml
priority: ["computed", "provided"]
formula: "operating_profit / financial_expense"
fallback: "financial_ratios.interest_coverage_ratio"
tolerance: 0.5  # 0.5x absolute
```
- **Why Hybrid:** DB may use EBITDA instead of EBIT
- **Tolerance:** 0.5x accounts for definition differences

#### Inventory Turnover
```yaml
priority: ["provided", "computed"]  # Prefer DB
formula: "cost_of_goods_sold / inventory"
fallback: "financial_ratios.inventory_turnover"
tolerance: 0.5  # 0.5x absolute
```
- **Why Prefer DB:** Uses average inventory (more accurate)
- **Our Formula:** Uses year-end inventory (less accurate)
- **Tolerance:** High tolerance for average vs year-end

#### Receivables Turnover
```yaml
priority: ["computed"]
formula: "revenue / accounts_receivable"
fallback: "Not in DB, derive from DSO"
derivation: "receivables_turnover = 365 / days_sales_outstanding"
```
- **Why Compute:** DB has DSO but not receivables_turnover
- **Derivation:** Can calculate from DB's DSO metric

#### EBIT Margin
```yaml
priority: ["computed", "provided"]
formula: "operating_profit / revenue"
fallback: "financial_ratios.ebit_margin"
tolerance: 0.02  # 2% absolute percentage points
```
- **Why Hybrid:** Verify consistency with DB value
- **Low Tolerance:** Should be very close

#### Financial Leverage
```yaml
priority: ["computed", "provided"]
formula: "total_assets / equity_total"
fallback: "financial_ratios.financial_leverage"
tolerance: 0.2  # 0.2x absolute
```
- **Why Hybrid:** DB definition may vary (some use Debt/Equity)
- **Tolerance:** Accounts for definition differences

#### EBITDA Margin (if needed)
```yaml
priority: ["provided"]
source: "Not in DB, would need to compute"
formula: "(operating_profit + depreciation) / revenue"
notes: "EBITDA not in income_statement, need depreciation from cash flow"
```

---

## 4. DISABLED Metrics (14)

**Policy:** Cannot calculate due to missing data in Vietnamese DB schema.

### Banking Metrics (4)
**CRITICAL FINDING:** Vietnamese DB lacks banking-specific income statement fields.

| Metric | Missing Data | Impact |
|--------|--------------|--------|
| **nim** (Net Interest Margin) | No `interest_income`, `interest_expense` | Can't compute core banking profitability |
| **npl_ratio** (Non-Performing Loans) | No loan breakdown in balance_sheet | Can't assess credit quality |
| **car** (Capital Adequacy) | No tier 1 capital, risk-weighted assets | Can't assess regulatory compliance |
| **ldr** (Loan-to-Deposit) | No total loans, customer deposits | Can't assess liquidity profile |

#### Workaround for NIM
```python
# Best available proxy using aggregate financial income/expense
def calculate_nim_proxy(financial_income, financial_expense, total_assets):
    net_financial_income = financial_income - financial_expense
    return (net_financial_income / total_assets) * 100
```
- **Less Accurate:** Includes non-interest financial income/expenses
- **Status:** Better than nothing, but clearly marked as proxy

### Insurance Metrics (2)
| Metric | Missing Data | Impact |
|--------|--------------|--------|
| **combined_ratio** | No claims, underwriting expenses | Can't assess underwriting profit |
| **loss_ratio** | No claims expensed, premium income | Can't assess claims experience |

### Industry-Specific Metrics (4)
| Metric | Industry | Missing Data |
|--------|----------|--------------|
| **rd_to_sales** | Pharma, Tech | No separate R&D disclosure in Vietnamese GAAP |
| **same_store_sales** | Retail | Store-level operational data |
| **occupancy_rate** | Real Estate | Property-level occupancy data |
| **oil_gas_production** | Oil & Gas | Production volume data |

### Other Disabled (4)
| Metric | Reason |
|--------|--------|
| **ev_to_ebit** | Complex EV calculation, use DB value |
| **fixed_asset_turnover** | Not critical, use asset_turnover instead |
| **equity_to_charter_capital** | Vietnam-specific, not generally applicable |
| **debt_to_equity_adjusted** | Use standard debt_to_equity |

---

## 5. Database Schema Analysis

### Available Fields by Table

#### Balance Sheet (20 fields)
```sql
PRIMARY ASSETS:
- asset_current, cash_and_equivalents, short_term_investments
- accounts_receivable, inventory, current_assets_other
- asset_non_current, long_term_receivables, fixed_assets
- long_term_investments, non_current_assets_other, total_assets

LIABILITIES:
- liabilities_total, liabilities_current, liabilities_non_current

EQUITY:
- equity_total, share_capital, retained_earnings, equity_other
```

#### Income Statement (18 fields)
```sql
REVENUE & COSTS:
- revenue, net_revenue, cost_of_goods_sold, gross_profit

PROFIT METRICS:
- operating_profit, profit_before_tax, net_profit
- net_profit_parent_company, net_profit_parent_company_post

EXPENSES:
- financial_income, financial_expense, net_financial_income
- operating_expenses, corporate_income_tax, deferred_income_tax

OTHER:
- other_income, minority_interest, eps, revenue_growth, profit_growth
```

**CRITICAL GAP:** No `interest_income` or `interest_expense` separately.
Only aggregate `financial_income` and `financial_expense`.

#### Cash Flow Statement (22 fields)
```sql
OPERATING:
- net_cash_from_operating_activities
- depreciation_fixed_assets
- increase_decrease_receivables, inventory, payables

INVESTING:
- purchase_purchase_fixed_assets (CAPEX)
- proceeds_from_disposal_fixed_assets
- net_cash_from_investing_activities

FINANCING:
- proceeds_from_borrowings, repayments_of_borrowings
- dividends_paid, net_cash_from_financing_activities

CASH POSITION:
- cash_and_cash_equivalents_beginning/ending
- net_cash_flow_period
```

#### Financial Ratios (28 fields)
```sql
VALUATION:
- price_to_book, price_to_earnings, price_to_sales, ev_to_ebitda
- market_cap_billions, shares_outstanding_millions

PER-SHARE:
- eps_vnd, bvps_vnd

PROFITABILITY:
- gross_margin, ebit_margin, net_profit_margin
- roe, roa, roic

LEVERAGE:
- debt_to_equity, debt_to_equity_adjusted, interest_coverage_ratio
- financial_leverage, fixed_assets_to_equity

EFFICIENCY:
- asset_turnover, fixed_asset_turnover
- inventory_turnover, days_sales_outstanding
- days_inventory_outstanding, days_payable_outstanding
- cash_conversion_cycle

LIQUIDITY:
- current_ratio, quick_ratio, cash_ratio

OTHER:
- dividend_payout_ratio, beta, equity_to_charter_capital
- ebitda_billions, ebit_billions, ev_to_ebit
```

---

## 6. Implementation Guidelines

### Column Name Aliases
Use `data_contract.py` mappings to handle DB column name differences:

```python
# Code uses standard names, DB uses Vietnamese names
'total_equity' -> DB: 'equity_total'
'total_liabilities' -> DB: 'liabilities_total'
'current_liabilities' -> DB: 'liabilities_current'
'operating_cash_flow' -> DB: 'net_cash_from_operating_activities'
'capital_expenditure' -> DB: 'purchase_purchase_fixed_assets'
```

### Unit Conventions
- **Percentages:** Decimal format (0.20 = 20%)
- **Absolute Values:** Billions of VND (Vietnamese DB standard)
- **Ratios:** Pure number (2.5 = 2.5x)
- **Days:** Integer days

### Null Handling
```python
# Distinguish missing data from zero value
def safe_get(data, key):
    value = data.get(key)
    return None if value is None else float(value)

# Usage
if roe is None:
    return "N/A"  # Missing data
elif roe == 0.0:
    return "0.0%"  # Actual zero value
```

### Industry Classification
```python
# Use ICB sector codes from stock_industry table
BANKING = '80'  # Financials
INSURANCE = '8030'
REAL_ESTATE = '6010'
RETAIL = '5030'
TECHNOLOGY = '3020'
PHARMACEUTICAL = '4030'
```

### Validation Rules
```python
# Global rules
- Percentage metrics: -1.0 <= value <= 1.0 (decimal)
- Ratio metrics: value >= 0 (unless negative valid)
- Outlier detection: Flag values > 3 std deviations from mean
- Tolerance check: Warn if computed vs provided diff > tolerance
```

---

## 7. Special Cases & Workarounds

### Banking Analysis Limitations
**Problem:** Vietnamese DB lacks `interest_income` and `interest_expense` in income_statement.

**Solutions:**
1. **Use aggregate financial income/expense as proxy** (less accurate)
2. **Request schema enhancement** to add banking-specific fields
3. **External data integration** for banking metrics from specialized providers

### R&D Expense (Vietnamese GAAP)
**Problem:** R&D not separately disclosed under Vietnamese accounting standards.

**Workarounds:**
1. **Check data_json field** for detailed expense breakdown
2. **Use operating_expense ratio** as proxy (less accurate)
3. **Manual data entry** for key companies if critical

### Same-Store Sales (Retail)
**Problem:** Operational metric, not in financial statements.

**Solution:**
- **Manual data entry** from company reports
- **External data sources** for retail operational metrics
- **Revenue growth analysis** as alternative metric

---

## 8. Quality Assurance Checklist

### Data Quality Checks
- [ ] Verify all required inputs exist before calculation
- [ ] Check denominator != 0 for ratio calculations
- [ ] Validate results within reasonable ranges
- [ ] Compare computed vs provided for hybrid metrics
- [ ] Flag metrics where tolerance exceeded
- [ ] Log all fallback activations for audit trail

### Performance Optimization
- [ ] Pre-fetch all required data in single query
- [ ] Cache computed values for reuse
- [ ] Batch validation checks
- [ ] Minimize database roundtrips

### Documentation
- [ ] Document all formulas in code comments
- [ ] Reference metric_source_policy.yml in analysis modules
- [ ] Maintain version history for policy changes
- [ ] Provide user-facing explanation of metric sources

---

## 9. Next Steps

### Immediate (Phase 3 Completion)
1. **Review and approve** this policy document
2. **Update analysis modules** to reference policy file
3. **Implement metric calculator** following policy rules
4. **Add validation checks** for hybrid metrics

### Short-term (Phase 4)
1. **Create metric calculator module** (`metric_calculator.py`)
2. **Implement tolerance checking** for hybrid metrics
3. **Add data quality logging** for all metric retrievals
4. **Update industry-specific modules** with policy compliance

### Long-term (Enhancement)
1. **Schema enhancement** for banking-specific fields
2. **External data integration** for missing metrics
3. **Machine learning** for anomaly detection in metrics
4. **User preferences** for metric source selection

---

## 10. Conclusion

This metric source policy provides a **clear, auditable framework** for determining whether to trust pre-computed database values or recalculate from raw financial statements. It:

✅ **Classifies all 45 metrics** with clear rationale
✅ **Identifies 14 disabled metrics** due to DB schema limitations
✅ **Defines tolerance rules** for hybrid metrics
✅ **Provides implementation guidelines** for consistent application
✅ **Documents workarounds** for banking industry analysis

**Critical Success Factors:**
1. Strict adherence to policy in all analysis modules
2. Robust error handling for missing data
3. Comprehensive logging for audit trail
4. Regular review and policy updates as DB evolves

---

**Document Location:**
`/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/metric_source_policy.yml`

**Report Location:**
`/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/METRIC_SOURCE_POLICY_REPORT.md`

**Status:** ✅ COMPLETE - Ready for Phase 4 implementation
