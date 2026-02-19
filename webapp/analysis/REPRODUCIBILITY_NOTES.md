# Reproducibility Notes

Vietnamese Financial Analysis Webapp - How to Get Same Results from Same Database

**Version:** 1.0.0
**Date:** 2026-02-16
**Author:** Engineering Team

---

## Overview

This document explains how to reproduce identical results when running analysis on the same database. It covers:

1. **Deterministic Operations** - Calculations that always produce the same output
2. **Non-Deterministic Operations** - Calculations that may vary
3. **Year Selection Rules** - How years are chosen for analysis
4. **Random Seeds** - Where randomness is used (if any)
5. **Best Practices** - How to ensure reproducibility

---

## 1. Deterministic Operations

### 1.1 Financial Ratio Calculations

**Status:** ✅ Fully Deterministic

All financial ratio calculations are deterministic:

- **ROE, ROA, Margins**: Simple arithmetic operations
- **Working Capital Efficiency**: DSO, DIO, DPO, CCC
- **Leverage Ratios**: Debt/Equity, Current Ratio, Quick Ratio
- **Altman Z-Score**: Fixed formula with 5 components
- **Piotroski F-Score**: Rule-based scoring (9 binary criteria)

**How to Reproduce:**
```python
# Same inputs → Same outputs
income = {'net_profit_parent_company': 9188000000000, 'year': 2024}
balance = {'total_equity': 32668000000000, 'year': 2024}

# ROE will always be: 9188000000000 / 32668000000000 = 0.2813
```

### 1.2 Source Field Priority (Deterministic)

The reconciliation module uses deterministic field priority:

1. **Net Profit**: `net_profit_parent_company` → `net_income`
2. **Revenue**: `net_revenue` → `revenue`
3. **Equity**: `equity_total` → `total_equity`
4. **Assets**: `assets_current` → `current_assets`

**Example:**
```python
# If both fields present, always use first priority
income = {
    'net_profit_parent_company': 9000000000000,  # ← Used
    'net_income': 9500000000000  # ← Ignored
}
```

### 1.3 Reconciliation Tolerances (Fixed)

Tolerances are hardcoded and deterministic:

```python
DEFAULT_TOLERANCES = {
    "ratio": 0.05,      # 5%
    "margin": 0.03,     # 3%
    "multiple": 0.10,   # 10%
    "turnover": 0.05,   # 5%
    "days": 0.05,       # 5%
    "leverage": 0.05,   # 5%
}
```

### 1.4 Dict Order Independence

**Status:** ✅ Fully Deterministic

Calculations do NOT depend on Python dict order:

```python
# All three produce identical ROE
income1 = {'year': 2024, 'net_income': 1000}
income2 = {'net_income': 1000, 'year': 2024}
income3 = {'year': 2024, 'net_income': 1000, 'extra': 999}
```

---

## 2. Non-Deterministic Operations

### 2.1 Risk Analysis (Price History Dependent)

**Status:** ⚠️ Input-Dependent (Non-Deterministic across time)

Risk metrics depend on historical price data:

- **Volatility**: Changes as new price data arrives
- **Beta**: Changes as market/stock prices update
- **VaR**: Changes with price history
- **Max Drawdown**: May change with new data
- **Sharpe Ratio**: Changes with price history

**How to Reproduce:**
```python
# Must use EXACT same price history data
price_history = [
    {'time': '2024-01-01', 'close': 100.0},
    {'time': '2024-01-02', 'close': 102.0},
    # ... identical data
]

engine = RiskAnalysisEngine(price_history)
result = engine.calculate_volatility()
```

### 2.2 PENDING Status Transitions

**Status:** ⚠️ Data-Dependent Transitions

Risk metrics transition from PENDING → OK as data fills:

```python
# Day 1: PENDING (insufficient data)
price_history = [data for 5 days]
result = engine.calculate_volatility()  # → PENDING_PRICE_DATA

# Day 10: OK (sufficient data)
price_history = [data for 10 days]
result = engine.calculate_volatility()  # → OK
```

**Reproduction Rule:** Same price history = same status

### 2.3 Database Query Ordering

**Status:** ⚠️ Potentially Non-Deterministic

SQL queries without explicit ORDER BY may return rows in any order:

```python
# Non-deterministic order
cursor.execute("SELECT * FROM income_statement WHERE symbol = 'FPT'")

# Deterministic order
cursor.execute("""
    SELECT * FROM income_statement
    WHERE symbol = 'FPT'
    ORDER BY year DESC, updated_at DESC
""")
```

**Best Practice:** Always use ORDER BY in production code.

---

## 3. Year Selection Rules

### 3.1 Latest Year with Data

**Rule:** Select most recent year with complete data

```python
# Database has: 2020, 2021, 2022, 2023, 2024
# Analysis uses: 2024 (if data complete)

# If 2024 incomplete:
# Analysis uses: 2023 (if complete)
```

### 3.2 Year-Over-Year Comparisons

**Rule:** Compare current year (Y) with previous year (Y-1)

```python
# For Piotroski F-Score improvement checks:
current_year = 2024
previous_year = 2023  # Automatically selected

# If 2023 missing:
improvement_score = 0  # Cannot evaluate
```

### 3.3 Multi-Year Averages

**Rule:** Use average when appropriate (not yet implemented)

```python
# Future: ROA could use average assets
avg_assets = (assets_2024 + assets_2023) / 2
roa = net_income_2024 / avg_assets

# Current: Uses simple division
roa = net_income_2024 / assets_2024
```

---

## 4. Random Seeds

### 4.1 Current Usage

**Status:** ✅ No Random Seeds Used

The analysis engine does NOT use randomness:

- No `random.random()` calls
- No Monte Carlo simulations
- No bootstrap sampling
- No stochastic processes

### 4.2 Future Considerations

If randomness is added (e.g., Monte Carlo VaR), use:

```python
import random

# Set seed for reproducibility
random.seed(42)  # Fixed seed

# Now random operations are deterministic
result = monte_carlo_simulation()
```

---

## 5. Data Contract Compliance

### 5.1 Column Aliases

**Status:** ✅ Deterministic Resolution

Column names are resolved deterministically via aliases:

```python
COLUMN_ALIASES = {
    'total_equity': ['equity_total', 'owner_equity'],
    'current_assets': ['assets_current'],
    # ...
}
```

### 5.2 Null Handling

**Status:** ✅ Deterministic Null Handling

All null values are handled consistently:

```python
# Division by zero → None
# Missing fields → None or 0 (documented per function)
# Null inputs → "Không đủ dữ liệu" status
```

### 5.3 Unit Conventions

**Status:** ✅ Fixed Unit System

All values in VND (Vietnamese Dong):

- **Raw values**: In VND (e.g., 9188000000000)
- **Display**: Converted to billions (9,188B VND)
- **Calculations**: Always use raw VND values

---

## 6. Reproducibility Checklist

To ensure reproducible results:

### ✅ Input Data
- [ ] Use identical database snapshot
- [ ] Verify no updates between runs
- [ ] Use same symbol/year parameters

### ✅ Code Version
- [ ] Use same git commit/tag
- [ ] Verify no code changes
- [ ] Check dependency versions

### ✅ Configuration
- [ ] Use default tolerances (unless intentionally changed)
- [ ] Verify no config overrides
- [ ] Check environment variables

### ✅ Execution
- [ ] Run on same Python version
- [ ] Use same database (file path)
- [ ] Capture exact input parameters

---

## 7. Troubleshooting Non-Reproducible Results

### Issue 1: Different Financial Ratios

**Possible Causes:**
- Database updated between runs
- Different year selected
- Rounding differences

**Solution:**
```python
# Check database timestamp
cursor.execute("SELECT MAX(updated_at) FROM financial_ratios WHERE symbol = 'FPT'")

# Check which year was used
print(f"Year: {income_statement['year']}")

# Use exact same rounding
round(value, 6)  # 6 decimal places
```

### Issue 2: Different Risk Metrics

**Possible Causes:**
- Price history updated
- Different time windows
- Missing data points

**Solution:**
```python
# Count price history points
print(f"Price points: {len(price_history)}")

# Check date range
dates = [p['time'] for p in price_history]
print(f"Range: {min(dates)} to {max(dates)}")

# Verify identical data
assert price_history1 == price_history2
```

### Issue 3: PENDING vs OK Status

**Possible Causes:**
- Insufficient data points
- Missing market data for beta
- Different minimum thresholds

**Solution:**
```python
# Check data point count
print(f"Have: {len(returns)}, Need: {MIN_DAYS['volatility']}")

# Check market data availability
print(f"Market data: {len(market_history)} points")
```

---

## 8. Golden Outputs for Validation

Use these known-good outputs for validation:

### FPT 2024
- **ROE**: ~28% (0.28-0.30 range)
- **ROA**: ~18% (0.18-0.20 range)
- **Net Margin**: ~25% (0.25-0.27 range)

### VCB 2024
- **ROE**: ~22% (0.20-0.25 range)
- **ROA**: ~2% (0.018-0.022 range) - Banking sector

### HPG 2024
- **Net Margin**: ~10% (0.08-0.12 range) - Steel sector
- **Gross Margin**: ~19% (0.18-0.22 range)

**Note:** These are approximate ranges. Actual values depend on database.

---

## 9. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-16 | Initial reproducibility documentation |

---

## 10. Contact & Support

For reproducibility issues:
- **Engineering Team**: engineering@vietnam-financial-app.com
- **Data Quality Team**: data-quality@vietnam-financial-app.com
- **GitHub Issues**: https://github.com/your-repo/issues

---

**Last Updated:** 2026-02-16
**Document Status:** ✅ Active
