# Data Contract Module - Quick Reference

## Overview

This document provides a quick reference for the data contract module created for the Vietnamese Financial Analysis Webapp.

## Files Created

1. **`DATA_DICTIONARY.md`** (18 KB) - Comprehensive documentation of all DB columns
2. **`data_contract.py`** (24 KB) - Python module with column mappings and utility functions

## Critical Column Mappings

### Balance Sheet

| Code Name | DB Column | Notes |
|-----------|-----------|-------|
| `total_liabilities` | `liabilities_total` | Total debt |
| `current_liabilities` | `liabilities_current` | Short-term debt |
| `total_equity` | `equity_total` | Shareholder equity |
| `current_assets` | `assets_current` | Short-term assets |

### Income Statement

| Code Name | DB Column | Notes |
|-----------|-----------|-------|
| `net_income` | `net_profit` or `net_income` | Bottom line profit |
| `operating_profit` | `operating_profit` | Operating profit |
| `profit_before_tax` | `profit_before_tax` | Used for EBIT calc |

### Cash Flow Statement

| Code Name | DB Column | Notes |
|-----------|-----------|-------|
| `operating_cash_flow` | `net_cash_from_operating_activities` | Cash from operations |
| `capital_expenditure` | `purchase_purchase_fixed_assets` | **Typically NEGATIVE** |

## Unit Conventions

- **VND**: Raw amounts (e.g., 1,000,000,000,000)
- **decimal**: Ratios/margins (e.g., 0.20 = 20%)
- **x**: Multiples (e.g., P/E = 10x, Current Ratio = 1.5x)
- **days**: Day metrics (e.g., DSO = 45 days)

## Quick Usage Examples

### Import and Use

```python
from data_contract import get_value, format_value, calculate_free_cash_flow

# Get value with automatic alias resolution
total_liabilities = get_value(balance_sheet, "total_liabilities")

# Calculate Free Cash Flow (handles negative CapEx automatically)
fcf = calculate_free_cash_flow(
    get_value(cash_flow, "operating_cash_flow"),
    get_value(cash_flow, "capital_expenditure")
)

# Format for display
print(format_value(15000000000, 'revenue', 'billions'))  # "15.00 tỷ"
print(format_value(0.20, 'roe', 'percent'))  # "20.0%"
print(format_value(1.5, 'current_ratio', 'auto'))  # "1.50x"
```

### Safe Calculations

```python
from data_contract import safe_divide, safe_sum

# Safe division (handles None and zero)
debt_to_equity = safe_divide(
    get_value(balance_sheet, "total_liabilities"),
    get_value(balance_sheet, "total_equity")
)

# Safe sum (ignores None values)
total_expenses = safe_sum(
    get_value(income_statement, "selling_expense"),
    get_value(income_statement, "admin_expense"),
    get_value(income_statement, "financial_expense")
)
```

## Common Pitfalls Avoided

### 1. Column Name Mismatches
```python
# ❌ Old way (brittle)
liab = balance_sheet.get('liabilities_total', 0)

# ✅ New way (handles aliases)
liab = get_value(balance_sheet, 'total_liabilities')
```

### 2. Negative CapEx in FCF Calculation
```python
# ❌ Wrong (gives incorrect result if CapEx is negative)
fcf = operating_cash_flow - capex

# ✅ Correct (always subtracts absolute value)
fcf = calculate_free_cash_flow(operating_cash_flow, capex)
```

### 3. Division by Zero
```python
# ❌ Risky
roe = net_income / equity

# ✅ Safe
roe = safe_divide(net_income, equity, default=None)
```

## Column Aliases Supported

The module supports these common aliases:

- **Debt**: `long_term_debt`, `debt_non_current`, `non_current_debt`
- **Payables**: `accounts_payable`, `payables`
- **Retained Earnings**: `retained_earnings`, `retained_profit`
- **Revenue**: `revenue`, `net_revenue`, `total_revenue`, `sales`
- **COGS**: `cost_of_goods_sold`, `cogs`, `cost_of_revenue`
- **Net Income**: `net_profit`, `net_income`, `profit_after_tax`

See `data_contract.py` for complete list.

## Testing

Run the module's built-in tests:

```bash
cd /path/to/webapp/analysis
python3 data_contract.py
```

Expected output:
```
Example 1: Get value with alias resolution
  Total Liabilities: 400.00 tỷ

Example 2: Calculate ratios
  Debt/Equity: 0.67x

Example 3: Free Cash Flow
  Free Cash Flow: 90.00 tỷ

Example 4: Format ROE as percentage
  ROE: 12.5%

Example 5: Working Capital
  Working Capital: 800.00 tỷ
```

## Migration Guide

### For Existing Code

**Before:**
```python
# Accessing DB columns directly
liab = balance_sheet.get('liabilities_total', 0)
current_liab = balance_sheet.get('liabilities_current', 0)
equity = balance_sheet.get('equity_total', 0)

# Manual FCF calculation
ocf = cash_flow.get('net_cash_from_operating_activities', 0)
capex = cash_flow.get('purchase_purchase_fixed_assets', 0)
fcf = ocf - capex  # Wrong if capex is negative!
```

**After:**
```python
# Using data_contract
from data_contract import get_value, calculate_free_cash_flow

liab = get_value(balance_sheet, 'total_liabilities')
current_liab = get_value(balance_sheet, 'current_liabilities')
equity = get_value(balance_sheet, 'total_equity')

# Automatic FCF calculation (handles negative CapEx)
fcf = calculate_free_cash_flow(
    get_value(cash_flow, 'operating_cash_flow'),
    get_value(cash_flow, 'capital_expenditure')
)
```

## Next Steps

1. **Update existing analysis modules** to use `data_contract` functions
2. **Add new column aliases** to `COLUMN_ALIASES` as needed
3. **Update DATA_DICTIONARY.md** when adding new columns
4. **Run tests** to ensure all mappings work correctly

## Support

For issues or questions:
1. Check `DATA_DICTIONARY.md` for column definitions
2. Check `data_contract.py` for available functions
3. Use `get_unit()` to check unit conventions
4. Use `format_value()` for consistent display formatting

## Version History

- **v1.0.0** (2026-02-15): Initial release with comprehensive column mappings and utility functions
