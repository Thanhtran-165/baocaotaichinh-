# Technology Analysis Module - Quick Reference Guide

## Quick Import

```python
from webapp.analysis import analyze_technology_company
```

## Basic Usage

```python
result = analyze_technology_company(
    financial_ratios,    # Dict with ratios like gross_margin, roic, etc.
    balance_sheet,       # Dict with assets, liabilities, equity
    income_statement,    # Dict with revenue, expenses, profit
    cash_flow=None       # Optional dict with cash flow data
)
```

## Output Structure

```python
{
    "metrics": {
        "rd_intensity": {...},
        "employee_productivity": {...},
        "asset_light_ratio": {...},
        "gross_margin": {...},
        "operating_margin": {...},
        "roic": {...},
        "asset_turnover": {...},
        "revenue_growth": {...}
    },
    "scalability_score": {
        "overall_score": 82.5,
        "overall_score_formatted": "82.5/100",
        "overall_rating": "Cao khả năng mở rộng",
        "components": {...}
    },
    "summary": [
        "Insight 1",
        "Insight 2",
        ...
    ]
}
```

## Key Metrics

| Metric | Input Field | Formula |
|--------|-------------|---------|
| R&D/Revenue | operating_expenses, revenue | OpEx / Revenue |
| Employee Productivity | operating_expenses, revenue | Revenue / OpEx |
| Asset-Light Ratio | fixed_assets, total_assets | (Total - Fixed) / Total |
| Gross Margin | gross_profit, revenue | Gross Profit / Revenue |
| Operating Margin | operating_profit, revenue | Operating Profit / Revenue |
| ROIC | net_profit, tax, debt, equity, cash | NOPAT / (Debt + Equity - Cash) |
| Asset Turnover | revenue, total_assets | Revenue / Total Assets |
| Revenue Growth | revenue_growth from ratios | Direct from ratios |

## Scalability Score

- **Profitability (30%)**: Gross Margin, Operating Margin, ROIC
- **Efficiency (25%)**: Asset Turnover, Asset-Light Ratio
- **Innovation (25%)**: R&D Intensity
- **Growth (20%)**: Revenue Growth

## Rating Scales

### Gross Margin
- > 30%: Strong (Mạnh)
- 20-30%: Good (Khá)
- < 20%: Low (Thấp)

### Operating Margin
- > 15%: Excellent (Xuất sắc)
- 8-15%: Good (Tốt)
- < 8%: Low (Thấp)

### ROIC
- > 20%: Excellent (Xuất sắc)
- 12-20%: Good (Tốt)
- < 12%: Low (Thấp)

### Asset-Light Ratio
- > 70%: Highly Scalable (Độ mở rộng cao)
- 50-70%: Moderate (Trung bình)
- < 50%: Capital Intensive (Thâm dụng vốn)

### R&D Intensity
- > 5%: Innovation Leader (Dẫn đầu đổi mới sáng tạo)
- 2-5%: Active (Đầu tư R&D tích cực)
- < 2%: Low (Đầu tư R&D thấp)

### Scalability Score
- 75-100: Cao khả năng mở rộng (Highly Scalable)
- 60-74: Khả năng mở rộng tốt (Good Scalability)
- 45-59: Khả năng mở rộng trung bình (Moderate Scalability)
- 0-44: Khả năng mở rộng thấp (Low Scalability)

## Error Handling

All metrics gracefully handle:
- Missing fields (returns None or "N/A")
- Zero values (prevents division by zero)
- None values (safe calculations)

## Testing

```bash
# Run test suite
python3 webapp/analysis/test_technology_analysis.py

# Run demo
python3 webapp/analysis/demo_technology_analysis.py
```

## Files

- **Module**: `webapp/analysis/technology_analysis.py`
- **Tests**: `webapp/analysis/test_technology_analysis.py`
- **Demo**: `webapp/analysis/demo_technology_analysis.py`
- **README**: `webapp/analysis/TECHNOLOGY_ANALYSIS_README.md`
- **Summary**: `webapp/analysis/TECHNOLOGY_ANALYSIS_SUMMARY.md`

## Example: Software Company

```python
ratios = {
    "gross_margin": 72.0,
    "ebit_margin": 28.0,
    "roic": 32.0,
    "asset_turnover": 0.65,
    "revenue_growth": 45.0
}

bs = {
    "total_assets": 150000000000,
    "fixed_assets": 18000000000,
    "cash_and_equivalents": 85000000000,
    "liabilities_total": 25000000000,
    "equity_total": 125000000000
}

is_data = {
    "revenue": 97500000000,
    "operating_expenses": 35000000000,
    "gross_profit": 70200000000,
    "operating_profit": 27300000000
}

result = analyze_technology_company(ratios, bs, is_data)
# Result: 92.9/100 - Cao khả năng mở rộng
```

## Example: Hardware Company

```python
ratios = {
    "gross_margin": 19.5,
    "ebit_margin": 9.0,
    "roic": 16.5,
    "asset_turnover": 1.35,
    "revenue_growth": 18.0
}

bs = {
    "total_assets": 2500000000000,
    "fixed_assets": 950000000000,
    "cash_and_equivalents": 180000000000,
    "liabilities_total": 1200000000000,
    "equity_total": 1300000000000
}

is_data = {
    "revenue": 3375000000000,
    "operating_expenses": 550000000000,
    "gross_profit": 658125000000,
    "operating_profit": 303750000000
}

result = analyze_technology_company(ratios, bs, is_data)
# Result: 73.9/100 - Khả năng mở rộng tốt
```

## Tips

1. **Data Quality**: More complete data = more accurate analysis
2. **Sub-Sectors**: Software scores higher than hardware due to scalability
3. **R&D Proxy**: Uses operating expenses (R&D not separately disclosed)
4. **Growth Matters**: High growth can offset lower margins
5. **Asset-Light**: Higher ratios indicate better scalability

## Vietnamese Market Notes

- R&D expenses often bundled in COGS/Admin
- Employee headcount rarely available
- Recurring revenue seldom disclosed separately
- Use proxy metrics where direct data unavailable

---

**Version**: 1.0.0
**Last Updated**: 2026-02-15
**Status**: Production Ready ✓
