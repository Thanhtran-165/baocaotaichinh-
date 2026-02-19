# Multi-Source Financial Reports Updater

## Overview

The Multi-Source Financial Reports Updater is designed to load financial data from multiple sources in parallel, maximizing data throughput while respecting individual rate limits.

## Supported Sources

Currently, the system supports:

1. **VCI** (Vietnam Capital Investments)
   - **Rate Limit**: 60 requests/minute
   - **Coverage**: Comprehensive financial reports (balance sheet, income statement, cash flow, ratios)
   - **Status**: ✅ Fully operational

2. **TCBS** (Techcombank Securities)
   - **Rate Limit**: 60 requests/minute
   - **Coverage**: Stock price data (financial reports not currently available)
   - **Status**: ⚠️ Infrastructure in place, but no financial data available

## Architecture

### Key Features

1. **Independent Rate Limiting**: Each source has its own rate limit tracking
2. **Thread-Safe Database Operations**: Uses locks to prevent concurrent write conflicts
3. **Graceful Degradation**: If one source fails, others continue working
4. **Automatic Delays**: Calculates optimal delays based on rate limits

### Performance

- **Single Source (VCI)**: 60 requests/minute = 1 request/second
- **Dual Source (VCI + TCBS)**: Theoretical 120 requests/minute (when both sources have data)
- **Actual Performance**: Currently 60 req/min since only VCI provides financial reports

## Usage

### 1. Quick Command-Line Update

```bash
# Update a single stock (default: VCI source, yearly reports)
python3 scripts/cli/update_financial_reports.py VCB

# Output: ✅ Loaded 48 records for VCB
```

### 2. Interactive Mode

```bash
python3 scripts/cli/update_financial_reports.py
```

Follow the prompts to:
- Choose data source (VCI, TCBS, or both)
- Select report period (year/quarter)
- Define scope (single stock, list, VN30, or all stocks)

### 3. Programmatic Usage

#### Single Stock, Multi-Source

```python
from stock_database import StockDatabase
from stock_database.multi_source_updater import MultiSourceFinancialUpdater

with StockDatabase('vietnam_stocks.db') as db:
    # Initialize updater
    updater = MultiSourceFinancialUpdater(
        db.conn,
        vci_limit=60,  # VCI: 60 req/min
        tcbs_limit=60  # TCBS: 60 req/min
    )

    # Update from both sources
    result = updater.update_all_financial_reports_parallel(
        symbol='VCB',
        period='year',
        sources=['VCI', 'TCBS']
    )

    # Result structure:
    # {
    #     'balance_sheet': {'VCI': 12, 'TCBS': 0},
    #     'income_statement': {'VCI': 12, 'TCBS': 0},
    #     'cash_flow_statement': {'VCI': 12, 'TCBS': 0},
    #     'financial_ratios': {'VCI': 12, 'TCBS': 0}
    # }
```

#### Multiple Stocks

```python
from update_financial_reports import update_multiple_stocks

symbols = ['VCB', 'TCB', 'MBB']
results = update_multiple_stocks(
    symbols=symbols,
    period='year',
    sources=['VCI'],  # or ['VCI', 'TCBS']
    vci_limit=60,
    tcbs_limit=60
)

# Results: {symbol: {report_type: count}}
```

#### Batch Update VN30

```python
from update_financial_reports import update_vn30_stocks

results = update_vn30_stocks(
    period='year',
    sources=['VCI']
)
```

## Rate Limiting Details

### Per-Source Tracking

Each source maintains independent counters:

```python
{
    'VCI': {
        'minute_count': 45,      # Requests in current minute
        'hour_count': 1200,      # Requests in current hour
        'limit': 60,             # Max requests per minute
        'delay': 1.0             # Delay between requests (seconds)
    },
    'TCBS': {
        'minute_count': 30,
        'hour_count': 800,
        'limit': 60,
        'delay': 1.0
    }
}
```

### Rate Limit Behavior

1. **Minute Limit**: When approaching the per-minute limit, the system waits for the next minute window
2. **Hour Limit**: When approaching 2800 requests/hour (with buffer), waits for the next hour
3. **Automatic Delay**: Calculates `delay = max(0.6, 60.0 / limit)` to smooth out request distribution

### Monitoring Rate Limits

```python
# Get current rate limit statistics
stats = updater.get_rate_limit_stats()
print(f"VCI: {stats['VCI']['minute_count']}/{stats['VCI']['limit']} req/min")
print(f"TCBS: {stats['TCBS']['minute_count']}/{stats['TCBS']['limit']} req/min")
```

## Data Coverage

### Report Types

1. **Balance Sheet** (`balance_sheet`)
   - Assets (current, non-current, total)
   - Liabilities (current, non-current, total)
   - Equity
   - 29+ fields total

2. **Income Statement** (`income_statement`)
   - Revenue, operating income, net income
   - Cost of goods sold
   - Operating expenses
   - 25+ fields total

3. **Cash Flow Statement** (`cash_flow_statement`)
   - Operating activities
   - Investing activities
   - Financing activities
   - Net cash flow
   - 20+ fields total

4. **Financial Ratios** (`financial_ratios`)
   - Profitability ratios (ROE, ROA, etc.)
   - Liquidity ratios
   - Valuation ratios (P/E, P/B)
   - 30+ fields total

### Period Support

- **Yearly Reports**: Annual financial statements (recommended for most use cases)
- **Quarterly Reports**: Q1, Q2, Q3, Q4 statements

## Best Practices

### 1. Source Selection

**Use VCI for Financial Reports** (current recommendation)
```python
sources = ['VCI']
```
- VCI has comprehensive financial report coverage
- TCBS doesn't provide financial reports (only price data)

**Use Both Sources for Redundancy** (future-proofing)
```python
sources = ['VCI', 'TCBS']
```
- Infrastructure is ready when TCBS adds financial data
- Provides cross-validation when both sources have data

### 2. Rate Limit Management

**Conservative** (safe for long-running jobs)
```python
updater = MultiSourceFinancialUpdater(
    db.conn,
    vci_limit=50,   # Below actual limit
    tcbs_limit=50
)
```

**Aggressive** (maximum throughput)
```python
updater = MultiSourceFinancialUpdater(
    db.conn,
    vci_limit=60,   # At limit
    tcbs_limit=60
)
```

### 3. Error Handling

The system handles errors gracefully:

```python
try:
    result = updater.update_all_financial_reports_parallel(
        symbol='INVALID',
        period='year',
        sources=['VCI', 'TCBS']
    )
except Exception as e:
    print(f"Error: {e}")
    # Other sources continue unaffected
```

## Testing

### Test Multi-Source Updater

```bash
# Test with 3 VN30 stocks
python3 scripts/dev/test_multi_source.py
```

Expected output:
```
🚀 Test Multi-Source Financial Reports Updater
📊 Strategy: Load from VCI and TCBS in parallel
   - VCI: 60 requests/min
   - TCBS: 60 requests/min
   - Total: 120 requests/min

✅ VCB: 48 records loaded
   - balance_sheet: VCI: 12, TCBS: 0
   - income_statement: VCI: 12, TCBS: 0
   - cash_flow_statement: VCI: 12, TCBS: 0
   - financial_ratios: VCI: 12, TCBS: 0
```

## Troubleshooting

### Issue: "No module named 'vnstock'"

**Solution:**
```bash
pip install vnstock
```

### Issue: Rate limit exceeded

**Symptom:**
```
⚠️ Bạn đã gửi quá nhiều request tới VCI. Vui lòng thử lại sau 37 giây.
```

**Solution:**
- Wait for the rate limit to reset
- Use more conservative rate limits
- Avoid running multiple update jobs simultaneously

### Issue: TCBS returns no data

**Symptom:**
```
WARNING:[TCBS] Không có dữ liệu balance_sheet cho VCB
```

**Explanation:**
- TCBS currently doesn't provide financial reports
- Only VCI has financial data
- This is expected behavior

## File Structure

```
stock_database/
├── multi_source_updater.py       # Core multi-source logic
├── financial_reports_updater.py  # Legacy single-source updater
├── financial_reports_query.py    # Query interface
└── schema.py                     # Database schema

update_financial_reports.py       # Main CLI script
test_multi_source.py              # Test script
README_MULTI_SOURCE.md            # This file
```

## Migration from Single-Source

### Old Code (Legacy)

```python
from stock_database.financial_reports_updater import FinancialReportsUpdater

updater = FinancialReportsUpdater(db.conn, requests_per_minute=60)
result = updater.update_all_financial_reports('VCB', 'year', 'VCI')
```

### New Code (Multi-Source)

```python
from stock_database.multi_source_updater import MultiSourceFinancialUpdater

updater = MultiSourceFinancialUpdater(db.conn, vci_limit=60, tcbs_limit=60)
result = updater.update_all_financial_reports_parallel('VCB', 'year', ['VCI'])
```

**Benefits:**
- ✅ Same interface, just with source list instead of single source
- ✅ Ready for future sources
- ✅ Better rate limit management
- ✅ Thread-safe operations

## Future Enhancements

1. **True Parallel Execution**: Use ThreadPoolExecutor for actual concurrent requests
2. **More Sources**: Add support for additional data providers when available
3. **Smart Source Selection**: Automatically choose the best source based on data availability
4. **Caching**: Cache API responses to reduce redundant requests
5. **Progress Tracking**: Show real-time progress for batch updates

## Contributing

When adding new data sources:

1. Update `source_limits` in `__init__`
2. Add rate limit tracking variables
3. Implement source-specific delay calculation
4. Add source to task configuration in `update_all_financial_reports_parallel`
5. Update this documentation

## License

This module is part of the Vietnam Stock Database project.
