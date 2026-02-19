# Aviation Industry Analysis Module

## Overview

This module provides aviation-specific financial metrics and analysis for Vietnamese airlines. It calculates 12 key metrics, provides ratings for each, and generates an overall Aviation Efficiency Score.

## File Location

```
/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/aviation_analysis.py
```

## Usage

### Basic Usage

```python
from webapp.analysis.aviation_analysis import analyze_aviation_company

# Input: Financial data dictionaries
result = analyze_aviation_company(
    financial_ratios,
    balance_sheet,
    income_statement,
    cash_flow
)

# Output structure:
# {
#     'metrics': {
#         'operating_margin': 6.67,
#         'load_factor_proxy': 200.0,
#         'fuel_cost_ratio': 75.0,
#         ...
#         'aviation_efficiency_score': 73.8,
#         'aviation_rating': 'Tốt'
#     },
#     'ratings': {
#         'operating_margin': 'Tốt',
#         'load_factor': 'Tối_ưu',
#         ...
#     }
# }
```

### Getting Vietnamese Labels

```python
from webapp.analysis.aviation_analysis import get_aviation_metric_labels, get_aviation_rating_labels

# Get metric labels
labels = get_aviation_metric_labels()
# Returns: {'operating_margin': 'Biên_lợi_nhuận_hoạt_động', ...}

# Get rating labels
rating_labels = get_aviation_rating_labels()
# Returns: {'operating_margin': 'Đánh_giá_biên_lợi_nhuận', ...}
```

## Metrics Calculated

### 1. Operating Margin (Biên_lợi_nhuận_hoạt_động)
- **Formula**: Operating Income / Revenue
- **Rating**:
  - > 10%: Xuất_sắc (Excellent)
  - 5-10%: Tốt (Good)
  - 0-5%: Khá (Marginal)
  - < 0%: Thua_lỗ (Loss)

### 2. Load Factor Proxy (Tỷ_lệ_lấp đầy_ước_tính)
- **Formula**: Revenue / Fixed Assets × 100
- **Rating**:
  - > 50%: Tối_ưu (Optimal)
  - 30-50%: Tốt (Good)
  - 15-30%: Trung_bình (Average)
  - < 15%: Thấp (Low)

### 3. Fuel Cost Ratio (Tỷ_lệ_chi_phí_nhiên_liệu)
- **Formula**: COGS / Revenue × 100
- **Rating**:
  - < 50%: Thấp (Low sensitivity)
  - 50-70%: Trung_bình (Medium)
  - > 70%: Cao (High sensitivity)

### 4. Aircraft Utilization (Hiệu_suất_sử_dụng_tàu_bay)
- **Formula**: Revenue / Fixed Assets
- **Rating**:
  - > 0.5: Rất_tốt (Very Good)
  - 0.3-0.5: Tốt (Good)
  - 0.1-0.3: Trung_bình (Average)
  - < 0.1: Thấp (Low)

### 5. Debt/EBITDA (Nợ trên EBITDA)
- **Formula**: Total Debt / EBITDA
- **Rating**:
  - < 3: Tốt (Good)
  - 3-5: Chấp_nhận_được (Acceptable)
  - > 5: Rủi_ro_cao (High Risk)

### 6. Interest Coverage (Hệ_số_trả_lãi)
- **Formula**: Operating Income / Interest Expense
- **Rating**:
  - > 3: An_toàn (Safe)
  - 2-3: Chấp_nhận_được (Acceptable)
  - 1-2: Rủi_ro (Risk)
  - < 1: Nguy_cơ (Danger)

### 7. Working Capital (Vốn_làm_việc)
- **Formula**: Current Assets - Current Liabilities
- **Rating**:
  - Positive: Dương (Positive)
  - Negative: Âm (Negative - can be healthy for airlines with advance ticket sales)

### 8. Revenue per Employee Proxy (Doanh_thu_trên_nhân_sự_ước_tính)
- **Formula**: Revenue / (Selling + Admin Expenses)
- **Rating**:
  - > 5: Rất_hiệu_quả (Very Efficient)
  - 3-5: Hiệu_quả (Efficient)
  - 1.5-3: Trung_bình (Average)
  - < 1.5: Thấp (Low)

### 9. Fixed Asset Turnover (Vòng_quả_tài_sản_cố_định)
- **Formula**: Revenue / Fixed Assets
- **Rating**:
  - > 0.5: Tốt (Good)
  - 0.3-0.5: Trung_bình (Average)
  - < 0.3: Thấp (Low)

### 10. Net Margin (Biên_lợi_nhuận_ròng)
- **Formula**: Net Income / Revenue × 100
- Extracted from financial_ratios or calculated from income_statement

### 11. ROE (Return on Equity)
- **Formula**: Net Income / Equity × 100
- Extracted from financial_ratios or calculated from balance_sheet

### 12. CASK Proxy (Chi_phí_trên_ghế_ước_tính)
- **Formula**: Operating Costs / Revenue × 100
- **Rating**:
  - < 80%: Tốt (Good)
  - 80-95%: Trung_bình (Average)
  - > 95%: Cao (High)

## Aviation Efficiency Score

The overall efficiency score is calculated as a weighted average:

### Weight Breakdown:
- **Profitability (30%)**: Operating Margin, Net Margin, ROE
- **Cost Management (25%)**: Fuel Cost Ratio, CASK Proxy
- **Financial Health (25%)**: Debt/EBITDA, Interest Coverage
- **Asset Efficiency (20%)**: Fixed Asset Turnover, Aircraft Utilization

### Overall Rating:
- 80-100: Xuất_sắc (Excellent)
- 65-79: Tốt (Good)
- 50-64: Trung_bình (Average)
- 35-49: Yếu (Weak)
- 0-34: Kém (Poor)

### Component Scores:
Each component is scored 0-100 based on the underlying metrics, then weighted to calculate the overall score.

## Input Data Requirements

### financial_ratios (dict)
- `roe` or `return_on_equity`: Return on equity
- `net_profit_margin` or `net_margin`: Net profit margin

### balance_sheet (dict)
- `revenue` or `total_revenue`: Total revenue
- `operating_income` or `operating_profit`: Operating profit
- `net_income`: Net income
- `cogs`, `cost_of_goods_sold`, or `cost_of_revenue`: Cost of goods sold
- `selling_expense` or `sales_and_marketing_expenses`: Selling expenses
- `general_and_administrative_expenses` or `admin_expenses`: Admin expenses
- `interest_expense` or `interest_expense_net`: Interest expense
- `fixed_assets`, `property_plant_equipment`, or `ppe`: Fixed assets
- `total_assets`: Total assets
- `total_debt` or `total_liabilities`: Total debt
- `current_assets`: Current assets
- `current_liabilities`: Current liabilities
- `equity` or `total_equity`: Total equity

### cash_flow (dict)
- `ebitda`: Earnings before interest, taxes, depreciation, and amortization

## Error Handling

The module handles missing fields gracefully:
- If a metric cannot be calculated, it returns `None`
- If a rating cannot be determined, it returns `None`
- The efficiency score only uses available metrics

## Vietnamese Language Support

All metric names and ratings are provided in Vietnamese with underscores replacing spaces (e.g., `Biên_lợi_nhuận_hoạt_động`).

## Example Integration

```python
# In your webapp route or analysis function
from webapp.analysis import analyze_aviation_company, get_aviation_metric_labels

# Get financial data from database
financial_data = get_financial_data(stock_symbol)

# Analyze
result = analyze_aviation_company(
    financial_data['ratios'],
    financial_data['balance_sheet'],
    financial_data['income_statement'],
    financial_data['cash_flow']
)

# Get Vietnamese labels for display
labels = get_aviation_metric_labels()

# Display in template
return render_template('aviation_analysis.html',
    metrics=result['metrics'],
    ratings=result['ratings'],
    labels=labels
)
```

## Aviation-Specific Considerations

1. **Low Margin Business**: Airlines typically have low operating margins (5-10% is considered good)
2. **Fuel Sensitivity**: Fuel costs are 25-35% of operating costs, making airlines sensitive to oil prices
3. **Capital Intensive**: High debt levels are normal due to aircraft financing
4. **Advance Sales**: Negative working capital can be healthy due to advance ticket sales
5. **Seasonality**: Metrics should be compared year-over-year for same periods

## Testing

Run the test script to verify functionality:

```bash
cd /Users/bobo/Library/Mobile\ Documents/com~apple~CloudDocs/main\ sonet/Báo\ cáo\ tài\ chính/webapp/analysis
python3 -c "from aviation_analysis import analyze_aviation_company; print('Module loaded successfully')"
```

## Dependencies

None - uses only Python standard library and basic math operations.

## Version History

- **v1.0** (2025): Initial implementation with 12 metrics and efficiency score
