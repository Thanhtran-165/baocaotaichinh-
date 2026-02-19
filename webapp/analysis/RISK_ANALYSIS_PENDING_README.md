# Risk Analysis - PENDING Mechanism (Phase 6)

## Overview

Phase 6 implements a robust **PENDING mechanism** for the risk analysis engine, enabling graceful degradation when historical price data is being gradually filled. This ensures the webapp remains functional even when `stock_price_history` table has insufficient data.

## Key Features

### 1. Status Contracts

Every risk metric returns a standardized status contract:

```python
{
    "status": "OK" | "PENDING_PRICE_DATA" | "PENDING_MARKET_DATA" | "ERROR",
    "metric": "metric_name",
    "value": actual_value,  # Only present when status == "OK"
    "n": sample_size,
    "method": "calculation_method",
    "as_of": "YYYY-MM-DD",
    "have": current_data_points,  # Only for PENDING status
    "need": minimum_required,     # Only for PENDING status
    "message": "Human-readable Vietnamese message",
    # ... existing metric-specific fields
}
```

### 2. Status Types

| Status | Description | Example |
|--------|-------------|---------|
| `OK` | Metric successfully calculated | All requirements met |
| `PENDING_PRICE_DATA` | Waiting for more stock price data | Only 8 days, need 20 for VaR |
| `PENDING_MARKET_DATA` | Waiting for VNINDEX data | Beta cannot be calculated |
| `ERROR` | Calculation failed | Zero variance, invalid data |

### 3. Minimum Data Requirements

```python
MIN_DAYS = {
    'volatility': 5,      # 5 trading days
    'beta': 10,           # 10 trading days + market data
    'var': 20,            # 20 trading days
    'sharpe': 20,         # 20 trading days
    'max_drawdown': 2     # 2 trading days
}
```

## API Usage

### Single Metric Calculation

```python
from webapp.analysis.risk_analysis import RiskAnalysisEngine

# Initialize with price history
engine = RiskAnalysisEngine(
    price_history=price_data,  # From stock_price_history table
    market_history=vnindex_data,  # Optional
    risk_free_rate=0.05
)

# Calculate individual metric
beta_result = engine.calculate_beta()

if beta_result['status'] == 'OK':
    print(f"Beta: {beta_result['value']}")
elif beta_result['status'] == 'PENDING_PRICE_DATA':
    print(f"Need more data: {beta_result['have']}/{beta_result['need']} days")
elif beta_result['status'] == 'PENDING_MARKET_DATA':
    print(f"Need VNINDEX data")
```

### All Metrics with Overall Status

```python
# Calculate all metrics
result = engine.calculate_all_risk_metrics()

# Overall status
print(f"Overall: {result['overall_status']}")  # OK, PARTIAL, MOSTLY_PENDING, PENDING
print(f"Coverage: {result['coverage_pct']}%")
print(f"Metrics OK: {result['ok_metrics']}/{result['total_metrics']}")

# Check if data has changed
if result['needs_refresh']:
    print("New data available - consider recalculating")

# Access individual metrics
for metric_name, metric_data in result['metrics'].items():
    if metric_data['status'] == 'OK':
        print(f"{metric_name}: {metric_data['value']}")
```

### Data Requirements Check

```python
# Check what can be calculated
requirements = engine.get_data_requirements()

print("Requirements:")
for metric, days in requirements['requirements'].items():
    print(f"  {metric}: {days} days")

print("\nCurrent Availability:")
for key, value in requirements['current'].items():
    print(f"  {key}: {value}")

print("\nCan Calculate:")
for metric, can_calc in requirements['can_calculate'].items():
    status = "✓" if can_calc else "✗"
    print(f"  {status} {metric}")
```

## Overall Status Logic

The overall status is determined by coverage percentage:

| Coverage | Overall Status | Description |
|----------|---------------|-------------|
| 100% | `OK` | All metrics calculated successfully |
| 50-99% | `PARTIAL` | Most metrics OK, some pending |
| 1-49% | `MOSTLY_PENDING` | Few metrics OK, most pending |
| 0% | `PENDING` | No metrics can be calculated |

## Auto-Transition Example

As `stock_price_history` fills over time, metrics automatically transition from PENDING to OK:

```
Day 3:  Status PENDING (need 5 days for volatility)
Day 5:  Status OK ✓ (volatility now available)
Day 10: Status OK ✓ (beta now available)
Day 20: Status OK ✓ (VaR and Sharpe now available)
Day 30: Status OK (all metrics available)
```

**No code changes needed** - the transition is automatic!

## Metric-Specific Status Contracts

### Volatility

```python
# OK Example
{
    "status": "OK",
    "metric": "volatility",
    "value": 28.35,
    "n": 29,
    "method": "log_returns_std",
    "as_of": "2026-02-15",
    "daily_volatility": 0.0179,
    "annualized_volatility_pct": 28.35,
    "rating": "Trung bình",
    "color": "yellow"
}

# PENDING Example
{
    "status": "PENDING_PRICE_DATA",
    "metric": "volatility",
    "have": 3,
    "need": 5,
    "as_of": "2026-02-15",
    "message": "Cần ít nhất 5 ngày giao dịch để tính độ biến động (có 3 ngày)"
}
```

### Beta

```python
# OK Example
{
    "status": "OK",
    "metric": "beta",
    "value": 0.85,
    "n": 25,
    "method": "OLS_log_returns",
    "as_of": "2026-02-15",
    "beta": 0.85,
    "correlation": 0.72,
    "rating": "Trung bình",
    "interpretation": "Beta trung bình (0.85): Cổ phiếu biến động thấp hơn thị trường."
}

# PENDING (Market Data) Example
{
    "status": "PENDING_MARKET_DATA",
    "metric": "beta",
    "have": 25,
    "need": 10,
    "as_of": "2026-02-15",
    "message": "Cần dữ liệu VNINDEX để tính Beta",
    "missing_data": "VNINDEX"
}
```

### VaR (Value at Risk)

```python
# OK Example
{
    "status": "OK",
    "metric": "var",
    "value": 2.25,
    "n": 29,
    "method": "historical_percentile",
    "as_of": "2026-02-15",
    "var_95_pct": 2.25,
    "var_99_pct": 4.12,
    "rating": "Thấp",
    "interpretation": "Với mức tin cậy 95%, khả năng lỗ không vượt quá 2.25% trong 1 ngày."
}

# PENDING Example
{
    "status": "PENDING_PRICE_DATA",
    "metric": "var",
    "have": 15,
    "need": 20,
    "as_of": "2026-02-15",
    "message": "Cần ít nhất 20 ngày giao dịch để tính VaR (có 15 ngày)"
}
```

### Sharpe Ratio

```python
# OK Example
{
    "status": "OK",
    "metric": "sharpe_ratio",
    "value": 1.6,
    "n": 29,
    "method": "excess_return_over_volatility",
    "as_of": "2026-02-15",
    "sharpe_ratio": 1.6,
    "annualized_return": 15.2,
    "risk_free_rate": 5.0,
    "rating": "Tốt",
    "interpretation": "Sharpe tốt (1.6): Hiệu suất điều chỉnh rủi ro cao."
}
```

### Max Drawdown

```python
# OK Example
{
    "status": "OK",
    "metric": "max_drawdown",
    "value": 7.2,
    "n": 30,
    "method": "peak_to_trough",
    "as_of": "2026-02-15",
    "max_drawdown_pct": 7.2,
    "peak_price": 108.5,
    "trough_price": 100.7,
    "rating": "Trung bình",
    "color": "yellow",
    "interpretation": "Drawdown tối đa là 7.20% từ đỉnh 108.50."
}
```

## Error Handling

### ERROR Status Example

```python
# Zero Volatility Error (Sharpe)
{
    "status": "ERROR",
    "metric": "sharpe_ratio",
    "as_of": "2026-02-15",
    "error": "zero_volatility",
    "message": "Độ biến động bằng 0"
}

# Zero Market Variance Error (Beta)
{
    "status": "ERROR",
    "metric": "beta",
    "as_of": "2026-02-15",
    "error": "market_variance_zero",
    "message": "Phương sai thị trường bằng 0"
}

# Invalid Price Data Error (Max Drawdown)
{
    "status": "ERROR",
    "metric": "max_drawdown",
    "as_of": "2026-02-15",
    "error": "invalid_price_data",
    "message": "Dữ liệu giá không hợp lệ"
}
```

## Integration with Database

```python
from webapp.analysis.risk_analysis import analyze_stock_risk

# Analyze stock from database
result = analyze_stock_risk(
    db_path='/path/to/stocks.db',
    symbol='VCB',
    days=365,  # Lookback period
    risk_free_rate=0.05
)

print(f"Overall Status: {result['overall_status']}")
print(f"Coverage: {result['coverage_pct']}%")

# Access metrics
for metric_name, metric_data in result['metrics'].items():
    if metric_data['status'] == 'OK':
        print(f"{metric_name}: {metric_data.get('value', 'N/A')}")
```

## Frontend Integration Recommendations

### Display PENDING Status

```javascript
// React/Vue example
function renderMetric(metricData) {
    switch (metricData.status) {
        case 'OK':
            return (
                <div className="metric-ok">
                    <h3>{metricData.metric}: {metricData.value}</h3>
                    <p>{metricData.interpretation}</p>
                    <span className="badge">{metricData.rating}</span>
                </div>
            );

        case 'PENDING_PRICE_DATA':
            return (
                <div className="metric-pending">
                    <h3>{metricData.metric} - Đang chờ dữ liệu</h3>
                    <p>
                        Cần thêm dữ liệu: {metricData.have}/{metricData.need} ngày
                    </p>
                    <div className="progress-bar">
                        <div style={{
                            width: `${(metricData.have / metricData.need) * 100}%`
                        }} />
                    </div>
                </div>
            );

        case 'PENDING_MARKET_DATA':
            return (
                <div className="metric-pending">
                    <h3>{metricData.metric} - Đang chờ dữ liệu thị trường</h3>
                    <p>{metricData.message}</p>
                </div>
            );

        case 'ERROR':
            return (
                <div className="metric-error">
                    <h3>{metricData.metric} - Lỗi</h3>
                    <p>{metricData.message}</p>
                </div>
            );
    }
}
```

### Overall Status Display

```javascript
function renderOverallStatus(result) {
    const statusConfig = {
        'OK': { icon: '✓', color: 'green', text: 'Đầy đủ' },
        'PARTIAL': { icon: '◐', color: 'yellow', text: 'Một phần' },
        'MOSTLY_PENDING': { icon: '○', color: 'orange', text: 'Đang chờ' },
        'PENDING': { icon: '○', color: 'gray', text: 'Chưa có dữ liệu' }
    };

    const config = statusConfig[result.overall_status];

    return (
        <div className={`overall-status ${config.color}`}>
            <span className="icon">{config.icon}</span>
            <span className="text">{config.text}</span>
            <span className="coverage">{result.coverage_pct}% hoàn thành</span>
            {result.needs_refresh && (
                <span className="refresh-hint">Dữ liệu mới có sẵn</span>
            )}
        </div>
    );
}
```

## Testing

Run the comprehensive test suite:

```bash
cd /path/to/webapp/analysis
python3 test_risk_pending.py
```

The test suite demonstrates:
- Status contracts (OK, PENDING, ERROR)
- Auto-transitions from PENDING to OK as data fills
- needs_refresh flag for data availability changes
- Overall status aggregation (OK, PARTIAL, MOSTLY_PENDING, PENDING)
- Per-metric minimum requirements tracking
- Graceful degradation without code changes

## Benefits

1. **Graceful Degradation**: Webapp remains functional even with insufficient data
2. **User Transparency**: Clear messaging about what data is needed
3. **Auto-Recovery**: No code changes needed when data fills
4. **Progressive Enhancement**: Metrics become available as data accumulates
5. **Error Resilience**: Proper error handling for edge cases
6. **Monitoring**: Built-in data quality tracking

## Migration Guide

### Before (v1.0.0)

```python
# Old API - could return None or raise errors
beta_result = engine.calculate_beta()
if beta_result.get('beta') is not None:
    print(f"Beta: {beta_result['beta']}")
```

### After (v2.0.0)

```python
# New API - always returns valid status contract
beta_result = engine.calculate_beta()
if beta_result['status'] == 'OK':
    print(f"Beta: {beta_result['value']}")
elif beta_result['status'] == 'PENDING_PRICE_DATA':
    print(f"Need more data: {beta_result['have']}/{beta_result['need']} days")
```

## Key Principle

> **When price history is filled, NO code changes needed - status automatically transitions PENDING → OK.**

This ensures backward compatibility and future-proof design.

## Version History

- **v2.0.0** (Phase 6): PENDING mechanism with status contracts
- **v1.0.0**: Initial implementation without graceful degradation

## Files Modified

- `/webapp/analysis/risk_analysis.py` - Core implementation
- `/webapp/analysis/test_risk_pending.py` - Comprehensive test suite
- `/webapp/analysis/RISK_ANALYSIS_PENDING_README.md` - This documentation

## Support

For questions or issues, refer to the test suite examples or check the inline documentation in `risk_analysis.py`.
