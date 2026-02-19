# Metric Source Policy - Quick Reference Card

**Version:** 1.0.0 | **Date:** 2026-02-15

---

## 📊 Metric Classification Summary

| Category | Count | Symbol | Rule |
|----------|-------|--------|------|
| **COMPUTED** | 15 | 🧮 | Always calculate from statements |
| **PROVIDED** | 12 | 📦 | Must use financial_ratios table |
| **HYBRID** | 8 | 🔀 | Try computed, fallback to DB |
| **DISABLED** | 14 | ❌ | Missing data in DB |

---

## 🧮 COMPUTED Metrics (Always Recalculate)

### Profitability (4)
```
gross_margin          = gross_profit / revenue
operating_margin      = operating_profit / revenue
net_margin            = net_profit / revenue
fcf_margin            = (ocf - capex) / revenue
```

### Liquidity (2)
```
current_ratio         = asset_current / liabilities_current
quick_ratio           = (asset_current - inventory) / liabilities_current
```

### Leverage (1)
```
debt_to_equity        = liabilities_total / equity_total
```

### Efficiency (2)
```
asset_turnover        = revenue / total_assets
ocf_to_sales          = ocf / revenue
```

### Working Capital (1)
```
working_capital       = asset_current - liabilities_current
```

### Other (5)
```
ebit_margin           = operating_profit / revenue
financial_leverage    = total_assets / equity_total
cost_to_income        = operating_expenses / (financial_income - financial_expense + operating_expenses)
receivables_turnover  = revenue / accounts_receivable
dividend_payout_ratio = dividends_paid / net_profit
```

---

## 📦 PROVIDED Metrics (Must Use DB)

### Valuation (4)
```
pe_ratio    → financial_ratios.price_to_earnings
pb_ratio    → financial_ratios.price_to_book
ev_ebitda   → financial_ratios.ev_to_ebitda
ps_ratio    → financial_ratios.price_to_sales
```

### Market Data (2)
```
beta             → financial_ratios.beta
dividend_yield   → (use dividend_payout_ratio)
```

### Complex (4)
```
roic                    → financial_ratios.roic
cash_ratio              → financial_ratios.cash_ratio
days_sales_outstanding  → financial_ratios.days_sales_outstanding
days_inventory_outstanding → financial_ratios.days_inventory_outstanding
```

### Cash Cycle (2)
```
days_payable_outstanding → financial_ratios.days_payable_outstanding
cash_conversion_cycle    → financial_ratios.cash_conversion_cycle
```

---

## 🔀 HYBRID Metrics (Computed First)

| Metric | Formula | Fallback | Tolerance |
|--------|---------|----------|-----------|
| **roe** | `net_profit / equity_total` | `financial_ratios.roe` | ±5% |
| **roa** | `net_profit / total_assets` | `financial_ratios.roa` | ±3% |
| **interest_coverage** | `operating_profit / financial_expense` | `financial_ratios.interest_coverage_ratio` | ±0.5x |
| **inventory_turnover** | `cogs / inventory` | `financial_ratios.inventory_turnover` | ±0.5x |
| **receivables_turnover** | `revenue / accounts_receivable` | `365 / DSO` | - |
| **ebit_margin** | `operating_profit / revenue` | `financial_ratios.ebit_margin` | ±2% |
| **financial_leverage** | `total_assets / equity_total` | `financial_ratios.financial_leverage` | ±0.2x |

---

## ❌ DISABLED Metrics (Missing Data)

### Banking (4) - CRITICAL
```
nim           → Missing: interest_income, interest_expense
npl_ratio     → Missing: non_performing_loans
car           → Missing: tier_1_capital, risk_weighted_assets
ldr           → Missing: total_loans, customer_deposits
```

### Insurance (2)
```
combined_ratio → Missing: claims_expensed, underwriting_expenses
loss_ratio     → Missing: claims_expensed, premium_income
```

### Industry-Specific (4)
```
rd_to_sales        → Pharma/Tech: No separate R&D disclosure
same_store_sales   → Retail: Operational metric
occupancy_rate     → Real Estate: Property-level data
oil_gas_production → Oil/Gas: Production data
```

### Other (4)
```
ev_to_ebit              → Use DB value
fixed_asset_turnover    → Use asset_turnover instead
equity_to_charter_cap   → Vietnam-specific
debt_to_equity_adjusted → Use standard debt_to_equity
```

---

## 🔑 Key Column Mappings

### Code Name → DB Column
```python
# Balance Sheet
total_equity      → equity_total
total_liabilities → liabilities_total
current_liabilities → liabilities_current
current_assets    → asset_current

# Income Statement
net_income        → net_profit
operating_profit  → operating_profit
revenue           → revenue

# Cash Flow
operating_cash_flow → net_cash_from_operating_activities
capital_expenditure → purchase_purchase_fixed_assets
```

---

## ✅ Validation Rules

### Global
- Percentages: `-1.0 <= value <= 1.0` (decimal format)
- Ratios: `value >= 0` (unless negative valid)
- Return `null` for missing data, NOT `0`

### Computed
- All required_inputs must be non-null
- Denominator must be `> 0` for ratios
- Result must pass validity_rules

### Provided
- Value must exist in `financial_ratios` table
- Value must pass validity_rules
- Flag if outside historical range

### Hybrid
- Try computed first
- If fail, use provided fallback
- If both exist, check tolerance
- If outside tolerance, flag for review

---

## 🏭 Industry Classification

```python
# ICB Sector Codes (Level 2)
BANKING      = '80'     # Financials
INSURANCE    = '8030'
REAL_ESTATE  = '6010'
RETAIL       = '5030'
TECHNOLOGY   = '3020'
PHARMACEUTICAL = '4030'
```

---

## 🚫 Critical Database Gaps

### Income Statement
```sql
-- MISSING: Banking-specific fields
interest_income         -- NOT AVAILABLE
interest_expense        -- NOT AVAILABLE (only financial_expense aggregate)

-- This breaks core banking metrics:
-- - NIM calculation
-- - Net interest income
-- - Spread analysis
```

### Balance Sheet
```sql
-- MISSING: Banking-specific fields
total_loans             -- NOT AVAILABLE
customer_deposits       -- NOT AVAILABLE
non_performing_loans    -- NOT AVAILABLE
tier_1_capital          -- NOT AVAILABLE
risk_weighted_assets    -- NOT AVAILABLE

-- This breaks regulatory metrics:
-- - CAR (Capital Adequacy Ratio)
-- - NPL Ratio
-- - LDR (Loan-to-Deposit)
```

---

## 🛠️ Implementation Tips

### 1. Always Use Column Aliases
```python
from webapp.analysis.data_contract import COLUMN_ALIASES

# Safe value extraction
def safe_get(data, key, default=None):
    # Try primary key
    value = data.get(key)
    if value is not None:
        return value

    # Try aliases
    if key in COLUMN_ALIASES:
        for alias in COLUMN_ALIASES[key]:
            value = data.get(alias)
            if value is not None:
                return value

    return default
```

### 2. Null Handling
```python
# Distinguish missing vs zero
def is_missing(value):
    return value is None or value == ''

def is_zero(value):
    return value == 0.0

# Usage
if is_missing(roe):
    return "N/A"      # No data
elif is_zero(roe):
    return "0.0%"     # Actual zero
else:
    return f"{roe:.2%}"
```

### 3. Tolerance Checking
```python
def check_tolerance(computed, provided, tolerance, tolerance_type='absolute'):
    if computed is None or provided is None:
        return True  # Can't check, assume OK

    diff = abs(computed - provided)

    if tolerance_type == 'absolute':
        return diff <= tolerance
    elif tolerance_type == 'relative':
        return diff <= (tolerance * abs(provided))
    else:
        raise ValueError(f"Unknown tolerance_type: {tolerance_type}")

# Usage
if not check_tolerance(computed_roe, db_roe, tolerance=0.05):
    logger.warning(f"ROE tolerance exceeded: computed={computed_roe:.4f}, db={db_roe:.4f}")
```

### 4. Hybrid Metric Pattern
```python
def get_hybrid_metric(metric_name, data, policy):
    # Try computed first
    if all(data.get(inp) is not None for inp in policy['required_inputs']):
        computed = calculate_metric(metric_name, data)

        # Check if fallback exists
        fallback_value = data.get(policy['fallback']['source'])

        if fallback_value is not None:
            # Check tolerance
            if check_tolerance(computed, fallback_value,
                             policy['fallback']['tolerance']):
                return computed  # Within tolerance, use computed
            else:
                # Outside tolerance, flag warning
                logger.warning(f"{metric_name}: computed vs DB diff > tolerance")
                return computed  # Still use computed (preferred source)
        else:
            return computed  # No fallback, use computed
    else:
        # Computation failed, use fallback
        return data.get(policy['fallback']['source'])
```

---

## 📝 Common Pitfalls

### ❌ Wrong
```python
# Using DB value for computed metric
roe = financial_ratios['roe']  # ❌ Violates policy

# Not handling nulls
debt_to_equity = liabilities / equity  # ❌ Crashes if equity is None

# Using wrong column names
total_assets = bs['total_assets']  # ❌ Should be bs.get('total_assets')
```

### ✅ Right
```python
# Computing from statements
roe = net_profit / equity_total  # ✅ Follows policy

# Safe null handling
debt_to_equity = safe_divide(liabilities, equity)  # ✅ Handles nulls

# Using column aliases
total_assets = safe_get(bs, 'total_assets', default=0)  # ✅ Uses aliases
```

---

## 📚 Reference Documents

- **Full Policy:** `metric_source_policy.yml`
- **Detailed Report:** `METRIC_SOURCE_POLICY_REPORT.md`
- **Data Contract:** `data_contract.py`
- **Database Schema:** `stock_database/schema.py`

---

## 🆘 Quick Help

### Q: Should I use financial_ratios.roe?
**A:** NO. Compute from `income_statement.net_profit / balance_sheet.equity_total`

### Q: How do I calculate NIM for banks?
**A:** Use proxy: `(financial_income - financial_expense) / total_assets`
But note: includes non-interest items, less accurate.

### Q: What if computed value differs from DB?
**A:**
- If tolerance OK → use computed (preferred)
- If tolerance exceeded → use computed + log warning
- Always document reason in code comments

### Q: How do I handle missing required_inputs?
**A:**
- For COMPUTED → return None (cannot compute)
- For HYBRID → use provided fallback
- For PROVIDED → return DB value if exists, else None

### Q: Should I use average or year-end balances?
**A:**
- **Year-end** (default): Use current period balance sheet
- **Average** (preferred): Use `(current + prior) / 2` if prior available
- **Document choice** in code comments

---

**Last Updated:** 2026-02-15
**Maintained By:** Core Analysis Team
**Version:** 1.0.0
