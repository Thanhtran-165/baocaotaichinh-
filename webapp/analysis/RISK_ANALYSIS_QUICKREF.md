# Risk Analysis - PENDING Mechanism Quick Reference

## Status Contract Structure

```python
# OK Status (metric calculated successfully)
{
    "status": "OK",
    "metric": "metric_name",
    "value": numeric_value,
    "n": sample_size,
    "method": "calculation_method",
    "as_of": "YYYY-MM-DD",
    # ... existing fields
}

# PENDING Status (waiting for data)
{
    "status": "PENDING_PRICE_DATA" | "PENDING_MARKET_DATA",
    "metric": "metric_name",
    "have": current_count,
    "need": minimum_required,
    "as_of": "YYYY-MM-DD",
    "message": "Vietnamese message"
}

# ERROR Status (calculation failed)
{
    "status": "ERROR",
    "metric": "metric_name",
    "as_of": "YYYY-MM-DD",
    "error": "error_code",
    "message": "Vietnamese message"
}
```

## Minimum Requirements

| Metric | Min Days | Dependencies |
|--------|----------|--------------|
| volatility | 5 | price data |
| beta | 10 | price + market data |
| var | 20 | price data |
| sharpe | 20 | price data |
| sortino | 20 | price data |
| expected_shortfall | 20 | price data |
| calmar | 20 | price data |
| max_drawdown | 2 | price data |

## Overall Status Calculation

```python
coverage_pct = (ok_metrics / total_metrics) * 100

if coverage_pct == 100:
    overall_status = "OK"
elif coverage_pct >= 50:
    overall_status = "PARTIAL"
elif coverage_pct > 0:
    overall_status = "MOSTLY_PENDING"
else:
    overall_status = "PENDING"
```

## Common Patterns

### Check Single Metric

```python
result = engine.calculate_beta()

if result['status'] == 'OK':
    use_metric(result['value'])
elif result['status'].startswith('PENDING'):
    show_pending_message(result['message'])
elif result['status'] == 'ERROR':
    show_error(result['message'])
```

### Check All Metrics

```python
result = engine.calculate_all_risk_metrics()

# Overall status
if result['overall_status'] == 'OK':
    print("All metrics available")
elif result['overall_status'] == 'PARTIAL':
    print(f"{result['coverage_pct']}% complete")

# Per-metric status
for name, metric in result['metrics'].items():
    if metric['status'] == 'OK':
        print(f"{name}: {metric.get('value', 'N/A')}")
```

### Check Data Requirements

```python
req = engine.get_data_requirements()

# Can we calculate beta?
if req['can_calculate']['beta']:
    beta = engine.calculate_beta()
else:
    print(f"Need {req['requirements']['beta']} days, have {req['current']['return_days']}")
```

### Detect Data Changes

```python
result = engine.calculate_all_risk_metrics()

if result['needs_refresh']:
    # New price data available
    # Consider updating UI or recalculating
    pass
```

## Status Flow Examples

### Volatility (needs 5 days)

```
Day 1-4: PENDING_PRICE_DATA (have: 3, need: 5)
Day 5+:  OK (value: 28.35)
```

### Beta (needs 10 days + market data)

```
Day 1-9:  PENDING_PRICE_DATA (have: 8, need: 10)
Day 10+:  OK (value: 0.85)
No market: PENDING_MARKET_DATA (missing_data: VNINDEX)
```

### VaR (needs 20 days)

```
Day 1-19: PENDING_PRICE_DATA (have: 15, need: 20)
Day 20+:  OK (value: 2.25)
```

## Error Codes

| Error Code | Metric | Cause |
|------------|--------|-------|
| zero_volatility | sharpe | All prices identical |
| market_variance_zero | beta | VNINDEX unchanged |
| invalid_price_data | max_drawdown | No or zero prices |
| zero_downside_deviation | sortino | No downside variation |
| zero_drawdown | calmar | No drawdown in window |

## Vietnamese Messages

Common messages for user display:

- `"Cần ít nhất 5 ngày giao dịch để tính độ biến động (có 3 ngày)"`
- `"Cần ít nhất 10 ngày giao dịch để tính Beta (có 8 ngày)"`
- `"Cần dữ liệu VNINDEX để tính Beta"`
- `"Cần ít nhất 20 ngày giao dịch để tính VaR (có 15 ngày)"`
- `"Phương sai thị trường bằng 0"`
- `"Dữ liệu giá không hợp lệ"`

## Testing Commands

```bash
# Run test suite
cd webapp/analysis
python3 test_risk_pending.py

# Test with real data
python3 -c "
from risk_analysis import analyze_stock_risk
result = analyze_stock_risk('stocks.db', 'VCB')
print(result['overall_status'])
"
```

## Frontend Integration Tips

1. **Always check status first** before accessing `value`
2. **Show progress bars** for PENDING status: `(have / need) * 100`
3. **Display Vietnamese messages** directly to users
4. **Use color coding**: OK (green), PENDING (yellow), ERROR (red)
5. **Refresh indicator**: Show badge when `needs_refresh == True`

## Backward Compatibility

Old code checking for `None` values:

```python
# OLD (v1.0.0)
if beta_result.get('beta') is not None:
    print(beta_result['beta'])
```

New code with status contracts:

```python
# NEW (v2.0.0)
if beta_result.get('status') == 'OK':
    print(beta_result['value'])
```

Both work! Old field names preserved for compatibility.

## Quick Debugging

```python
# Check what's available
req = engine.get_data_requirements()
print(req)

# Calculate single metric to see status
vol = engine.calculate_volatility()
print(f"Status: {vol['status']}")
if vol['status'] != 'OK':
    print(f"Reason: {vol.get('message', 'Unknown')}")

# Full dump
result = engine.calculate_all_risk_metrics()
import json
print(json.dumps(result, indent=2))
```

## Key Takeaway

**Status contracts enable graceful degradation - no more None values or errors!**
