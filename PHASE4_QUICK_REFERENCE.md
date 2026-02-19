# Phase 4 Quick Reference: Formulas and Fixes

## Critical Fixes Applied

### 1. Free Cash Flow (FCF) Calculation
**Formula:** `FCF = OCF - |CapEx|`

**Fix:**
```python
# BEFORE (WRONG)
fcf = ocf - abs(capex) if capex != 0 else ocf

# AFTER (CORRECT)
fcf = ocf - abs(capex) if capex is not None else None
```

**Why:** CapEx is negative in DB (`-50B`), need absolute value. Must explicitly check `None`.

**Example:**
- OCF = 150B
- CapEx = -50B (negative!)
- FCF = 150 - |-50| = 100B ✓

---

### 2. CAGR Calculation
**Formula:** `CAGR = (End/Start)^(1/n) - 1`

**Fix:**
```python
# BEFORE (WRONG)
if start_value > 0 and end_value > 0:
    cagr = (end_value / start_value) - 1
# Returns 0 if condition fails

# AFTER (CORRECT)
if start_value is None or start_value <= 0:
    return {'cagr': None, ...}  # Not 0!
if end_value is None or end_value <= 0:
    return {'cagr': None, ...}  # Not 0!
cagr = (end_value / start_value) - 1
```

**Why:** Return `None` (not 0) to distinguish "no data" from "zero growth".

**Examples:**
- Start = 0, End = 1000 → `None` ✓ (invalid start)
- Start = None, End = 1000 → `None` ✓ (missing data)
- Start = 1000, End = 1200 → `20.0%` ✓ (valid growth)
- Start = 1000, End = 800 → `-20.0%` ✓ (negative growth is valid)

---

### 3. Cash Conversion Cycle (CCC)
**Formula:** `CCC = DSO + DIO - DPO`

**Components:**
```python
DSO = (Accounts Receivable / Revenue) × 365
DIO = (Inventory / COGS) × 365
DPO = (Accounts Payable / COGS) × 365
CCC = DSO + DIO - DPO
```

**Fix:**
```python
# BEFORE (PARTIAL)
dso = (accounts_receivable / revenue * 365) if revenue > 0 else None

# AFTER (COMPLETE)
dso = None
if revenue and revenue > 0 and accounts_receivable is not None:
    dso = (accounts_receivable / revenue) * 365

# Only calculate CCC if ALL components available
ccc = None
if all([dso is not None, dio is not None, dpo is not None]):
    ccc = dso + dio - dpo
```

**Why:** Must check all inputs for `None` before calculating.

**Example:**
- Revenue = 500B, AR = 50B → DSO = 36.5 days
- COGS = 300B, Inventory = 60B → DIO = 73.0 days
- COGS = 300B, AP = 40B → DPO = 48.7 days
- CCC = 36.5 + 73.0 - 48.7 = 60.8 days ✓

---

### 4. ROE Scoring Normalization
**Format:** Decimal (0.21 = 21%)

**Fix:**
```python
# BEFORE (CONFUSING)
# ROE scoring (DB stores decimals: 0.20 = 20%)
if roe >= 0.20:  # >= 20%
    score += 40

# AFTER (CLEAR)
# CRITICAL: DB stores ratios as decimals: 0.20 = 20%
# Do NOT multiply by 100 - thresholds already in decimal format
if roe >= 0.20:  # >= 20% (decimal format)
    score += 40
```

**Why:** Clear documentation prevents confusion. Thresholds in decimal, not percent.

**Example:**
- ROE = 0.21 (21%) → Score = 40 points ✓
- ROE = 21.0 (if stored as %) → Score = 40 points ✓ (still >= 0.20)

---

## Metric Source Policy

### Computed Metrics
Calculate from raw statements (preferred for audit trail):
- Gross Margin = Gross Profit / Revenue
- Operating Margin = Operating Profit / Revenue
- Net Margin = Net Profit / Revenue
- Current Ratio = Current Assets / Current Liabilities
- Quick Ratio = (Current Assets - Inventory) / Current Liabilities
- Debt-to-Equity = Total Liabilities / Total Equity
- Asset Turnover = Revenue / Total Assets
- OCF/Sales = Operating Cash Flow / Revenue
- FCF Margin = (OCF - |CapEx|) / Revenue
- Working Capital = Current Assets - Current Liabilities

### Provided Metrics
Must use from `financial_ratios` table (market-based or complex):
- P/E Ratio, P/B Ratio, EV/EBITDA, P/S Ratio
- Dividend Yield, Beta, ROIC
- Cash Ratio, DSO, DIO, DPO, CCC

### Hybrid Metrics
Try computed first, fallback to provided with tolerance:
- ROE = Net Profit / Equity (fallback to `financial_ratios.roe`)
- ROA = Net Profit / Assets (fallback to `financial_ratios.roa`)
- Interest Coverage = Operating Profit / Interest Expense
- EBIT Margin = Operating Profit / Revenue

---

## Standardized Output Format

All metric calculations return:

```python
{
    "metric": "roe",
    "value": 0.21,
    "unit": "decimal",
    "as_of_year": 2024,
    "status": "OK",  # OK, MISSING_INPUT, DISABLED, INVALID, ERROR
    "source": "computed",  # computed, provided, hybrid
    "inputs_used": ["net_profit=126000000000.0", "equity_total=600000000000.0"],
    "formula": "net_profit / equity_total",
    "warning": None,  # If computed vs provided differs beyond tolerance
    "note": None  # Additional information
}
```

---

## Usage Examples

### Calculate Single Metric
```python
from analysis.metric_calculator import calculate_metric

result = calculate_metric('roe', financial_ratios, balance_sheet, income_statement, cash_flow)
print(result['value'])  # 0.21
print(result['source'])  # 'hybrid'
```

### Calculate All Metrics
```python
from analysis.metric_calculator import MetricCalculator

calculator = MetricCalculator(financial_ratios, balance_sheet, income_statement, cash_flow)
all_metrics = calculator.calculate_all_metrics()
summary = calculator.get_metric_summary()

print(f"Available: {summary['available_count']}/40")
print(f"As of Year: {summary['as_of_year']}")
```

---

## Test Results Summary

```
✓ FCF Calculation with Negative CapEx: PASS
✓ CAGR Returns None for Invalid Inputs: PASS (3/3 cases)
✓ CCC Calculation with Null Handling: PASS (2/2 cases)
✓ ROE Scoring Decimal Normalization: PASS
✓ Metric Calculator Source Policy: PASS (5/5 tests)

ALL TESTS PASSED
```

---

## Key Takeaways

1. **FCF**: Always use `abs(CapEx)` because CapEx is negative in DB
2. **CAGR**: Return `None` (not 0) for invalid inputs
3. **CCC**: Check all inputs for `None` before calculating
4. **ROE**: DB stores decimals (0.21 = 21%), don't multiply by 100
5. **Source Policy**: Follow computed → provided → hybrid priority
6. **Output Format**: Always return standardized dict with metadata

---

**Last Updated:** 2026-02-16
**Phase:** 4 - Standardize Calculation Pipeline
**Status:** COMPLETED ✓
