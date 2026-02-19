# Real Estate Analysis Module - Quick Start Guide

## Quick Import

```python
from webapp.analysis import analyze_real_estate_company
```

## Basic Usage

```python
# Prepare your financial data
result = analyze_real_estate_company(
    financial_ratios=financial_ratios_dict,
    balance_sheet=balance_sheet_dict,
    income_statement=income_statement_dict,
    cash_flow=cash_flow_dict
)
```

## Access Results

```python
# Get health score
health_score = result['health_score']['total_score']
rating = result['health_score']['overall_rating']

# Get specific metric
inventory_ratio = result['metrics']['inventory_to_total_assets']['value']
debt_to_equity = result['metrics']['debt_to_equity']['value']

# Get summary
strengths = result['summary']['key_strengths']
risks = result['summary']['key_risks']
recommendations = result['summary']['recommendations']
```

## Required Data Fields

### Minimum Required (for basic analysis):
- `balance_sheet`: total_assets, inventory, cash_and_equivalents
- `financial_ratios`: debt_to_equity, gross_margin

### Recommended (for complete analysis):
- `balance_sheet`: All fields
- `financial_ratios`: All ratios
- `income_statement`: All fields
- `cash_flow`: Operating cash flows

## All Metrics

| Metric | Key Fields | Output |
|--------|-----------|--------|
| Inventory/Total Assets | inventory, total_assets | Ratio + Rating |
| Project Quality | inventory, asset_non_current | 2 sub-metrics |
| Debt/Equity | debt_to_equity or liabilities/equity | Ratio + Rating |
| Cash/ST Debt | cash, liabilities_current | Ratio + Rating |
| Interest Coverage | interest_coverage_ratio or EBIT/interest | Ratio + Rating |
| Gross Margin | gross_margin or (revenue-cogs)/revenue | % + Rating |
| Revenue Pattern | revenue, operating_cash_flow | Analysis text |
| Working Capital | asset_current, liabilities_current | Amount + Rating |
| Health Score | All above | 0-100 + Rating |

## Rating Scales

### Inventory/Total Assets
- 40-70%: Bình thường (Normal)
- > 70%: Cần xem xét (Review needed)
- < 40%: Thấp (Low)

### Debt/Equity
- < 100%: Thận trọng (Conservative)
- 100-200%: Bình thường (Normal)
- 200-300%: Mở rộng mạnh (Aggressive)
- > 300%: Rủi ro cao (Risky)

### Cash/ST Debt
- > 1.0: Mạnh (Strong)
- 0.5-1.0: Đủ (Adequate)
- < 0.5: Rủi ro thanh khoản (Liquidity Risk)

### Interest Coverage
- > 3.0: An toàn (Safe)
- 1.5-3.0: Đủ (Adequate)
- < 1.5: Rủi ro (Risky)

### Gross Margin
- > 40%: Xuất sắc (Excellent)
- 25-40%: Tốt (Good)
- < 25%: Thấp (Low)

### Health Score
- 80-100: Sức khỏe tốt (Good Health)
- 60-79: Sức khỏe khá (Fair Health)
- 40-59: Sức khỏe trung bình (Average Health)
- < 40: Sức khỏe yếu (Poor Health)

## Error Handling

The module handles missing data gracefully:
- Missing fields return `None` for values
- Rating becomes "Không có dữ liệu" (No data)
- Analysis continues with available data
- No exceptions raised for missing data

## Run Test

```bash
python3 test_realestate_analysis.py
```

## Full Example

See `test_realestate_analysis.py` for a complete working example with sample data.

## File Locations

- **Module:** `webapp/analysis/realestate_analysis.py`
- **Test:** `test_realestate_analysis.py`
- **Docs:** `REALESTATE_ANALYSIS_MODULE.md`
- **Summary:** `PHASE2_REALESTATE_SUMMARY.md`

## Support

For issues or questions, refer to the full documentation in `REALESTATE_ANALYSIS_MODULE.md`.
