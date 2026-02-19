# Technology Industry Analysis Module

## Overview

The Technology Analysis module provides specialized financial analysis for Vietnamese technology companies. It calculates technology-specific metrics and generates a comprehensive scalability score.

## File Location

```
/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/technology_analysis.py
```

## Features

### Technology-Specific Metrics

#### 1. **R&D Intensity (R&D/Revenue)**
- **Formula**: Operating Expenses / Revenue
- **Note**: Vietnamese tech companies often bundle R&D in COGS/Admin expenses, so we use operating expenses as a proxy
- **Rating**:
  - > 5%: Innovation Leader (Dẫn đầu đổi mới sáng tạo)
  - 2-5%: Active (Đầu tư R&D tích cực)
  - < 2%: Low (Đầu tư R&D thấp)

#### 2. **Employee Productivity**
- **Proxy Formula**: Revenue / Operating Expenses
- **Interpretation**: Higher ratio indicates better operational efficiency
- **Rating**:
  - > 3.0x: Excellent (Xuất sắc)
  - 2.0-3.0x: Good (Tốt)
  - 1.5-2.0x: Average (Trung bình)
  - < 1.5x: Low (Thấp)

#### 3. **Asset-Light Ratio**
- **Formula**: (Total Assets - Fixed Assets) / Total Assets × 100
- **Interpretation**: Higher ratios indicate more scalable business models
- **Rating**:
  - > 70%: Highly Scalable (Độ mở rộng cao)
  - 50-70%: Moderate (Trung bình)
  - < 50%: Capital Intensive (Thâm dụng vốn)

#### 4. **Gross Margin**
- **Industry Benchmarks**:
  - Software/Services: 30-50%+
  - Hardware/Integration: 15-25%
- **Rating**:
  - > 30%: Strong (Mạnh)
  - 20-30%: Good (Khá)
  - < 20%: Low (Thấp)

#### 5. **Operating Margin**
- **Formula**: Operating Profit / Revenue × 100
- **Rating**:
  - > 15%: Excellent (Xuất sắc)
  - 8-15%: Good (Tốt)
  - < 8%: Low (Thấp)

#### 6. **Return on Invested Capital (ROIC)**
- **Formula**: NOPAT / (Debt + Equity - Cash) × 100
- **Rating**:
  - > 20%: Excellent (Xuất sắc)
  - 12-20%: Good (Tốt)
  - < 12%: Low (Thấp)

#### 7. **Asset Turnover**
- **Formula**: Revenue / Total Assets
- **Rating**:
  - > 1.0x: Excellent (Xuất sắc)
  - 0.7-1.0x: Good (Tốt)
  - 0.5-0.7x: Average (Trung bình)
  - < 0.5x: Low (Thấp)

#### 8. **Revenue Growth**
- **Rating**:
  - > 20%: High Growth (Tăng trưởng cao)
  - 10-20%: Moderate Growth (Tăng trưởng trung bình)
  - 0-10%: Low Growth (Tăng trưởng thấp)
  - < 0%: Declining (Giảm)

### Tech Scalability Score

The overall scalability score is a composite metric with weighted components:

| Component | Weight | Metrics Included |
|-----------|--------|------------------|
| **Profitability** | 30% | Gross Margin, Operating Margin, ROIC |
| **Efficiency** | 25% | Asset Turnover, Asset-Light Ratio |
| **Innovation** | 25% | R&D Intensity (proxy) |
| **Growth** | 20% | Revenue Growth, Margin Expansion |

**Overall Rating Scale**:
- 75-100: Highly Scalable (Cao khả năng mở rộng)
- 60-74: Good Scalability (Khả năng mở rộng tốt)
- 45-59: Moderate Scalability (Khả năng mở rộng trung bình)
- 0-44: Low Scalability (Khả năng mở rộng thấp)

## Usage

### Basic Usage

```python
from webapp.analysis import analyze_technology_company

# Input data
financial_ratios = {
    "gross_margin": 35.5,
    "roic": 18.2,
    "asset_turnover": 0.85,
    "revenue_growth": 22.5
}

balance_sheet = {
    "total_assets": 1000000000000,
    "fixed_assets": 250000000000,
    "cash_and_equivalents": 150000000000,
    "liabilities_total": 400000000000,
    "equity_total": 600000000000
}

income_statement = {
    "revenue": 800000000000,
    "net_revenue": 750000000000,
    "operating_expenses": 250000000000,
    "gross_profit": 300000000000,
    "operating_profit": 120000000000,
    "net_profit": 90000000000,
    "corporate_income_tax": 30000000000
}

cash_flow = {
    "net_cash_from_operating_activities": 95000000000
}

# Analyze
result = analyze_technology_company(
    financial_ratios,
    balance_sheet,
    income_statement,
    cash_flow
)

# Access results
print(f"Scalability Score: {result['scalability_score']['overall_score_formatted']}")
print(f"Rating: {result['scalability_score']['overall_rating']}")

# Access individual metrics
rd_intensity = result['metrics']['rd_intensity']
print(f"R&D Intensity: {rd_intensity['value_formatted']} ({rd_intensity['rating_vi']})")

# View summary
for point in result['summary']:
    print(f"  - {point}")
```

### Output Structure

```python
{
    "metrics": {
        "rd_intensity": {
            "value": 31.2,
            "value_formatted": "31.2%",
            "rating": "Innovation Leader",
            "rating_vi": "Dẫn đầu đổi mới sáng tạo",
            "note": "Proxy: Chi phí hoạt động/Doanh thu...",
            "label": "R&D/Doanh thu",
            "label_en": "R&D/Revenue"
        },
        # ... other metrics
    },
    "scalability_score": {
        "overall_score": 82.5,
        "overall_score_formatted": "82.5/100",
        "overall_rating": "Cao khả năng mở rộng",
        "overall_rating_en": "Highly Scalable",
        "components": {
            "profitability": {
                "score": 88.3,
                "weight": 30,
                "label": "Khả năng sinh lời",
                "label_en": "Profitability"
            },
            # ... other components
        }
    },
    "summary": [
        "Đầu tư mạnh vào R&D (31.2% của doanh thu)",
        "Biên lợi nhuận gộp cao (35.5%) - lợi thế cạnh tranh bền vững",
        # ... other summary points
    ]
}
```

## Vietnamese Technology Company Characteristics

### Data Availability Considerations

1. **R&D Disclosure**: Most Vietnamese tech companies don't separately disclose R&D expenses
   - **Solution**: Use operating expenses as a proxy
   - **Note**: This includes both R&D and other operational costs

2. **Employee Data**: Headcount data is often unavailable
   - **Solution**: Use revenue/operating expenses as a productivity proxy

3. **Recurring Revenue**: Few companies break out recurring vs. project-based revenue
   - **Solution**: Focus on margin stability and growth patterns

### Industry Sub-Sectors

#### Software/SaaS Companies
- **Expected Metrics**:
  - Gross Margin: 50-80%
  - Asset-Light Ratio: 80-95%
  - R&D Intensity: 15-30%
  - High ROIC: 20-40%

#### Hardware Companies
- **Expected Metrics**:
  - Gross Margin: 15-25%
  - Asset-Light Ratio: 40-60%
  - Asset Turnover: > 1.0x
  - Lower margins but higher volume

#### IT Services/Integration
- **Expected Metrics**:
  - Gross Margin: 20-35%
  - Asset-Light Ratio: 60-80%
  - Labor-intensive: Lower productivity ratios
  - Moderate growth: 10-20%

## Testing

Run the test suite:

```bash
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính"
python3 webapp/analysis/test_technology_analysis.py
```

Test cases include:
1. Full data analysis
2. Minimal/incomplete data handling
3. Hardware tech company profile
4. Software company profile
5. Edge case (zero values)

## Integration with Webapp

The module is integrated into the analysis package:

```python
# In webapp/analysis/__init__.py
from .technology_analysis import analyze_technology_company

# Available as:
from webapp.analysis import analyze_technology_company
```

## Error Handling

The module gracefully handles:
- Missing financial data fields
- Zero values in denominators
- None values in calculations
- Incomplete financial statements

All metrics return `None` or "N/A" when data is insufficient.

## Dependencies

- Python 3.7+
- Standard library only (dataclasses, typing)
- No external packages required

## Future Enhancements

Potential improvements:
1. Employee headcount data integration
2. Recurring revenue analysis
3. Customer acquisition cost (CAC) metrics
4. Lifetime value (LTV) calculations
5. Cash burn rate for startups
6. SaaS metrics (ARR, MRR, churn)
7. Patent/portfolio valuation

## Related Modules

- `core_analysis.py`: General financial analysis
- `aviation_analysis.py`: Aviation industry analysis
- `retail_analysis.py`: Retail industry analysis
- `realestate_analysis.py`: Real estate industry analysis
- `banking_analysis.py`: Banking industry analysis

## Author & Version

- **Module**: technology_analysis.py
- **Version**: 1.0.0
- **Part of**: Core Analysis Engine
- **Last Updated**: 2026-02-15

## License

Part of the Báo cáo tài chính (Financial Reports) web application.
