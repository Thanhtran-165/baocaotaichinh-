# Reconciliation System - Quick Start Guide

## Overview

The Reconciliation System automatically compares computed financial metrics (calculated from raw statements) against provided values (from the `financial_ratios` table) to detect data quality issues.

## Quick Start

### 1. Test via Python Script

```bash
# Run the test suite
python3 test_reconciliation.py

# Expected output:
# - Single metric reconciliation
# - Multiple metrics reconciliation
# - Discrepancy detection summary
# - Multi-year comparison
```

### 2. Start the API Server

```bash
# Start FastAPI server
uvicorn webapp.app:app --reload --host 0.0.0.0 --port 8000

# Server will be available at:
# http://localhost:8000
```

### 3. Test API Endpoints

```bash
# Reconcile all metrics for FPT 2024
curl "http://localhost:8000/api/metrics/FPT/reconcile?year=2024"

# Reconcile specific metrics
curl "http://localhost:8000/api/metrics/FPT/reconcile?year=2024&metrics=roe,roa,net_profit_margin"

# Reconcile single metric
curl "http://localhost:8000/api/metrics/FPT/reconcile/roe?year=2024"

# Use latest year (omit year parameter)
curl "http://localhost:8000/api/metrics/FPT/reconcile"
```

## API Response Format

### Single Metric Response

```json
{
  "symbol": "FPT",
  "year": 2024,
  "metric": "roe",
  "metric_type": "ratio",
  "computed": 0.058631,
  "provided": 0.286909,
  "delta_abs": 0.228278,
  "delta_pct": 79.56,
  "status": "FAIL",
  "tolerance": 0.05,
  "tolerance_pct": 5.0,
  "inputs_used": [
    "net_profit_parent_company=7857.0B",
    "equity_total=35727.5B"
  ],
  "formula": "net_profit_parent_company / equity_total"
}
```

### Multiple Metrics Response

```json
{
  "symbol": "FPT",
  "year": 2024,
  "metrics": [
    { /* metric 1 */ },
    { /* metric 2 */ }
  ],
  "summary": {
    "total": 7,
    "ok": 1,
    "warn": 2,
    "fail": 3,
    "missing_input": 1,
    "not_applicable": 0
  }
}
```

## Status Codes

| Status | Meaning | Condition | Action |
|--------|---------|-----------|--------|
| **OK** | ✓ Within tolerance | delta_pct < tolerance | None |
| **WARN** | ⚠ Minor discrepancy | tolerance ≤ delta_pct < 2×tolerance | Monitor |
| **FAIL** | ❌ Major discrepancy | delta_pct ≥ 2×tolerance | Investigate |
| **MISSING_INPUT** | ⊘ Cannot compute | Required data missing | Add data |
| **NOT_APPLICABLE** | N/A Not for this industry | Market multiples, etc. | Skip |

## Default Tolerances

| Metric Type | Tolerance | Examples |
|-------------|-----------|----------|
| **ratio** | 5% | ROE, ROA, Current Ratio |
| **margin** | 3% | Net Margin, Gross Margin |
| **multiple** | 10% | P/E, P/B, EV/EBITDA |
| **turnover** | 5% | Asset Turnover, Inventory Turnover |
| **days** | 5% | DSO, DIO, DPO |
| **leverage** | 5% | Debt/Equity, Financial Leverage |

## Supported Metrics

### Profitability
- `roe` - Return on Equity
- `roa` - Return on Assets
- `roic` - Return on Invested Capital
- `net_profit_margin` - Net Profit Margin
- `gross_margin` - Gross Margin
- `ebit_margin` - EBIT Margin
- `operating_margin` - Operating Margin

### Liquidity
- `current_ratio` - Current Ratio
- `quick_ratio` - Quick Ratio
- `cash_ratio` - Cash Ratio

### Leverage
- `debt_to_equity` - Debt to Equity
- `debt_to_equity_adjusted` - Adjusted D/E
- `financial_leverage` - Financial Leverage

### Efficiency
- `asset_turnover` - Asset Turnover
- `fixed_asset_turnover` - Fixed Asset Turnover
- `inventory_turnover` - Inventory Turnover

### Days Metrics
- `days_sales_outstanding` - DSO
- `days_inventory_outstanding` - DIO
- `days_payable_outstanding` - DPO
- `cash_conversion_cycle` - CCC

### Valuation (NOT_APPLICABLE for computation)
- `price_to_earnings` - P/E Ratio
- `price_to_book` - P/B Ratio
- `price_to_sales` - P/S Ratio
- `ev_to_ebitda` - EV/EBITDA
- `ev_to_ebit` - EV/EBIT

## Python API Usage

### Direct Function Calls

```python
from webapp.analysis.reconciliation import reconcile_metric, reconcile_all_metrics
from stock_database.paths import default_db_path

db_path = default_db_path()

# Reconcile single metric
result = reconcile_metric(
    symbol="FPT",
    year=2024,
    metric="roe",
    db_path=db_path
)

print(f"Status: {result['status']}")
print(f"Computed: {result['computed']}")
print(f"Provided: {result['provided']}")
print(f"Difference: {result['delta_pct']}%")

# Reconcile multiple metrics
result = reconcile_all_metrics(
    symbol="FPT",
    year=2024,
    db_path=db_path,
    metrics=["roe", "roa", "net_profit_margin"]
)

print(f"Total: {result['summary']['total']}")
print(f"OK: {result['summary']['ok']}")
print(f"FAIL: {result['summary']['fail']}")
```

### Custom Tolerance

```python
# Use custom tolerance for specific metric
result = reconcile_metric(
    symbol="FPT",
    year=2024,
    metric="roe",
    db_path=db_path,
    tolerance=0.10  # 10% tolerance instead of 5%
)
```

## Common Issues & Solutions

### Issue 1: "MISSING_INPUT" Status

**Cause:** Required fields not available in database

**Solution:**
- For Current Ratio: Add `assets_current` and `liabilities_current` to balance_sheet
- For other metrics: Verify required columns exist in tables

### Issue 2: Large Discrepancies (FAIL Status)

**Possible Causes:**
1. Different calculation methodology (average vs year-end)
2. Different numerator/denominator definitions
3. Data entry error
4. Rounding differences

**Solutions:**
1. Contact data provider to verify methodology
2. Check if average balances are used
3. Cross-reference with other sources
4. Review data import process

### Issue 3: "NOT_APPLICABLE" Status

**Cause:** Metric requires market data (not in financial statements)

**Examples:**
- P/E, P/B ratios need stock price
- EV/EBITDA needs enterprise value

**Solution:** This is expected - these metrics cannot be computed from statements alone

## Best Practices

### 1. Run Regular Reconciliation

```bash
# Daily automated check
python3 test_reconciliation.py >> reconciliation_log.txt

# Or via API
curl "http://localhost:8000/api/metrics/FPT/reconcile" | jq .
```

### 2. Monitor Trends

```python
# Track reconciliation over time
for year in [2022, 2023, 2024]:
    result = reconcile_metric("FPT", year, "roe", db_path)
    print(f"{year}: {result['status']} ({result['delta_pct']}%)")
```

### 3. Set Up Alerts

```python
# Alert on FAIL statuses
result = reconcile_all_metrics("FPT", 2024, db_path)
if result['summary']['fail'] > 0:
    send_alert(f"Data quality issue: {result['summary']['fail']} FAIL metrics")
```

### 4. Document Findings

```python
# Log discrepancies for investigation
for metric in result['metrics']:
    if metric['status'] == 'FAIL':
        log_discrepancy(
            symbol=metric['symbol'],
            metric=metric['metric'],
            delta_pct=metric['delta_pct'],
            details=metric
        )
```

## Troubleshooting

### ImportError: No module named 'webapp'

**Solution:**
```bash
# Add to path or use PYTHONPATH
export PYTHONPATH="/path/to/project:$PYTHONPATH"
python3 test_reconciliation.py
```

### Database not found

**Solution:**
```bash
# Check database path
python3 -c "from stock_database.paths import default_db_path; print(default_db_path())"

# Verify file exists
ls -la vietnam_stocks.db
```

### API not responding

**Solution:**
```bash
# Check if uvicorn is installed
pip install uvicorn fastapi

# Start server manually
uvicorn webapp.app:app --reload
```

## Next Steps

1. ✓ Read the full report: `RECONCILIATION_REPORT.md`
2. ✓ Review test results: `RECONCILIATION_RESULTS_SUMMARY.md`
3. ✓ Run the test suite: `python3 test_reconciliation.py`
4. ✓ Start the API server: `uvicorn webapp.app:app --reload`
5. ✓ Test endpoints: `curl "http://localhost:8000/api/metrics/FPT/reconcile"`

## Support

For issues or questions:
1. Check the main report: `RECONCILIATION_REPORT.md`
2. Review test results: `RECONCILIATION_RESULTS_SUMMARY.md`
3. Run diagnostic: `python3 test_reconciliation.py`

---

**Version:** 1.0.0
**Last Updated:** 2026-02-15
**Status:** ✓ Production Ready
