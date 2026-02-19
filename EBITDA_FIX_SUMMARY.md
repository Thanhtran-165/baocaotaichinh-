# EBITDA Formula Fix - Aviation Analysis

## File Modified
`/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/aviation_analysis.py`

## Issues Found and Fixed

### 1. **Incorrect EBITDA Formula** (Lines 38-44)

**Before:**
```python
# EBITDA = Operating Income + D&A (not + COGS - D&A)
da = income_statement.get('depreciation_and_amortization') or 0
ebitda = cash_flow.get('ebitda') or (operating_income + da) or 0
```

**Problems:**
- Looking for `depreciation_and_amortization` in `income_statement` (doesn't exist in DB schema)
- Looking for `ebitda` in `cash_flow` (doesn't exist in DB schema)
- Using wrong column names

**After:**
```python
# EBITDA = Operating Profit + Depreciation + Amortization
# Priority: 1) Use ebitda from financial_ratios (already calculated), 2) Calculate from income_statement + cash_flow
ebitda = financial_ratios.get('ebitda_billions') * 1_000_000_000 if financial_ratios.get('ebitda_billions') else None
if ebitda is None or ebitda == 0:
    # Fallback: Calculate from operating_profit + depreciation_fixed_assets
    da = cash_flow.get('depreciation_fixed_assets') or 0
    ebitda = (operating_income or 0) + da
```

**Fixes:**
- Uses `ebitda_billions` from `financial_ratios` table (already calculated in DB)
- Falls back to calculation using `operating_profit` from `income_statement` + `depreciation_fixed_assets` from `cash_flow_statement`
- Correctly converts billions to absolute value (multiply by 1,000,000,000)
- Handles None and 0 values properly

### 2. **Incorrect DB Column Names** (Lines 22-36)

**Before:**
```python
total_debt = balance_sheet.get('total_debt') or balance_sheet.get('total_liabilities') or 0
current_assets = balance_sheet.get('current_assets') or 0
current_liabilities = balance_sheet.get('current_liabilities') or 0
equity = balance_sheet.get('equity') or balance_sheet.get('total_equity') or 0
```

**After:**
```python
total_debt = balance_sheet.get('total_debt') or balance_sheet.get('total_liabilities') or balance_sheet.get('liabilities_total') or 0
current_assets = balance_sheet.get('current_assets') or balance_sheet.get('assets_current') or 0
current_liabilities = balance_sheet.get('current_liabilities') or balance_sheet.get('liabilities_current') or 0
equity = balance_sheet.get('equity') or balance_sheet.get('total_equity') or balance_sheet.get('equity_total') or 0
```

**Fixes:**
- Added DB column name aliases matching actual schema:
  - `liabilities_total` (actual DB column) vs `total_liabilities` (code expectation)
  - `assets_current` (actual DB column) vs `current_assets` (code expectation)
  - `liabilities_current` (actual DB column) vs `current_liabilities` (code expectation)
  - `equity_total` (actual DB column) vs `total_equity` (code expectation)
- Also added `net_profit_parent_company` alias for `net_income`

### 3. **Truthy Bug Prevention** (Line 146)

**Before:**
```python
if interest_expense and interest_expense > 0:
    interest_coverage = operating_income / interest_expense
```

**After:**
```python
if interest_expense and interest_expense > 0 and operating_income:
    interest_coverage = operating_income / interest_expense
```

**Fix:**
- Added check for `operating_income` to prevent division when it's 0 or None
- Prevents incorrect calculations when operating_income is 0 (falsy but valid)

## Database Schema Reference

Based on `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/stock_database/schema.py`:

### income_statement table:
- `operating_profit` (line 301) ✓
- `net_profit_parent_company` (line 292) ✓
- NO `depreciation_and_amortization` column ✗

### cash_flow_statement table:
- `depreciation_fixed_assets` (line 327) ✓
- NO `ebitda` column ✗

### financial_ratios table:
- `ebitda_billions` (line 403) ✓
- `ebit_billions` (line 404) ✓

### balance_sheet table:
- Uses `assets_current`, `liabilities_current`, `equity_total` naming convention

## Test Results

All tests passed successfully:
1. ✓ EBITDA from financial_ratios (5.2 billion) → Correctly converted to 5,200,000,000
2. ✓ EBITDA calculated (1B op profit + 200M depreciation = 1.2B) → Debt/EBITDA = 2.5
3. ✓ Zero operating profit (should not cause truthy bug) → Correctly calculates 5.0

## Formula Summary

**Correct EBITDA Formula:**
```
EBITDA = Operating Profit + Depreciation + Amortization
```

**From DB columns:**
```
Option 1: Use financial_ratios.ebitda_billions × 1,000,000,000
Option 2: income_statement.operating_profit + cash_flow_statement.depreciation_fixed_assets
```

## Unit Consistency

- DB stores `ebitda_billions` in billions (needs conversion)
- DB stores absolute values for `operating_profit` and `depreciation_fixed_assets` (no conversion needed)
- All calculations maintain consistent units (absolute values in VND)

