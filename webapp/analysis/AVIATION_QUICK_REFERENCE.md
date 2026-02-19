# Aviation Analysis Module - Quick Reference

## Module Files

- **Main Module**: `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/aviation_analysis.py`
- **Documentation**: `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/AVIATION_README.md`
- **Package Init**: `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/__init__.py`

## Quick Import

```python
from webapp.analysis.aviation_analysis import (
    analyze_aviation_company,
    get_aviation_metric_labels,
    get_aviation_rating_labels
)
```

## Function Signature

```python
def analyze_aviation_company(
    financial_ratios: dict,
    balance_sheet: dict,
    income_statement: dict,
    cash_flow: dict
) -> dict
```

## Return Structure

```python
{
    'metrics': {
        # 12 key metrics + efficiency score + ratings
        'operating_margin': float,
        'load_factor_proxy': float,
        'fuel_cost_ratio': float,
        'aircraft_utilization': float,
        'debt_ebitda': float,
        'interest_coverage': float,
        'working_capital': float,
        'revenue_employee_proxy': float,
        'fixed_asset_turnover': float,
        'net_margin': float,
        'roe': float,
        'cask_proxy': float,
        'aviation_efficiency_score': float,
        'aviation_rating': str,
        'profitability_score': float,
        'cost_management_score': float,
        'financial_health_score': float,
        'asset_efficiency_score': float
    },
    'ratings': {
        'operating_margin': str,
        'load_factor': str,
        'fuel_sensitivity': str,
        'utilization': str,
        'debt_ebitda': str,
        'interest_coverage': str,
        'working_capital': str,
        'employee_efficiency': str,
        'fixed_asset_turnover': str,
        'cask': str
    }
}
```

## Key Metrics at a Glance

| Metric | Formula | Good Range | Vietnamese Label |
|--------|---------|------------|------------------|
| Operating Margin | Op Income / Revenue | > 5% | Biên_lợi_nhuận_hoạt_động |
| Load Factor Proxy | Revenue / Fixed Assets | > 30% | Tỷ_lệ_lấp đầy_ước_tính |
| Fuel Cost Ratio | COGS / Revenue | < 70% | Tỷ_lệ_chi_phí_nhiên_liệu |
| Aircraft Utilization | Revenue / Fixed Assets | > 0.3 | Hiệu_suất_sử_dụng_tàu_bay |
| Debt/EBITDA | Total Debt / EBITDA | < 5 | Nợ trên EBITDA |
| Interest Coverage | EBIT / Interest | > 2 | Hệ_số_trả_lãi |
| Working Capital | CA - CL | Any | Vốn_làm_việc |
| Revenue/Emp Proxy | Revenue / Op Expenses | > 3 | Doanh_thu_trên_nhân_sự_ước_tính |
| Fixed Asset Turnover | Revenue / Fixed Assets | > 0.3 | Vòng_quả_tài_sản_cố_định |
| Net Margin | Net Income / Revenue | > 4% | Biên_lợi_nhuận_ròng |
| ROE | Net Income / Equity | > 8% | ROE |
| CASK Proxy | Op Costs / Revenue | < 95% | Chi_phí_trên_ghế_ước_tính |

## Efficiency Score Weights

- **Profitability (30%)**: Operating Margin + Net Margin + ROE
- **Cost Management (25%)**: Fuel Cost Ratio + CASK Proxy
- **Financial Health (25%)**: Debt/EBITDA + Interest Coverage
- **Asset Efficiency (20%)**: Fixed Asset Turnover + Aircraft Utilization

## Rating Scale

| Score | Rating | Vietnamese |
|-------|--------|------------|
| 80-100 | Excellent | Xuất_sắc |
| 65-79 | Good | Tốt |
| 50-64 | Average | Trung_bình |
| 35-49 | Weak | Yếu |
| 0-34 | Poor | Kém |

## Input Field Mapping

### Required Fields (minimum):
- **Income Statement**: `revenue`, `operating_income`, `net_income`
- **Balance Sheet**: `fixed_assets`, `total_debt`, `equity`

### Optional Fields (with aliases):
- `revenue` = `total_revenue`
- `operating_income` = `operating_profit`
- `cogs` = `cost_of_goods_sold` = `cost_of_revenue`
- `fixed_assets` = `property_plant_equipment` = `ppe`
- `equity` = `total_equity`
- `total_debt` = `total_liabilities`

## Example Usage

```python
# Sample data
result = analyze_aviation_company(
    financial_ratios={'roe': 0.12, 'net_profit_margin': 0.08},
    balance_sheet={
        'fixed_assets': 30000000000000,
        'total_debt': 25000000000000,
        'equity': 15000000000000,
        'current_assets': 10000000000000,
        'current_liabilities': 12000000000000
    },
    income_statement={
        'revenue': 60000000000000,
        'operating_income': 4000000000000,
        'net_income': 4800000000000,
        'cogs': 45000000000000,
        'selling_expense': 3000000000000,
        'general_and_administrative_expenses': 2000000000000,
        'interest_expense': 1500000000000
    },
    cash_flow={'ebitda': 6000000000000}
)

# Access results
print(f"Efficiency Score: {result['metrics']['aviation_efficiency_score']}")
print(f"Rating: {result['metrics']['aviation_rating']}")
print(f"Operating Margin: {result['metrics']['operating_margin']}%")
print(f"Rating: {result['ratings']['operating_margin']}")
```

## Aviation Industry Specifics

1. **Low Margin Business**: 5-10% operating margin is good
2. **Fuel Sensitive**: 25-35% of costs are fuel
3. **Capital Intensive**: High debt is normal (aircraft financing)
4. **Advance Sales**: Negative working capital can be healthy
5. **Asset Heavy**: Fixed assets are aircraft and infrastructure

## Error Handling

- Missing data returns `None` for that metric
- Efficiency score calculated from available metrics only
- No exceptions raised for missing fields

## Testing

```python
# Quick test
python3 -c "from webapp.analysis.aviation_analysis import analyze_aviation_company; print('OK')"
```

## Integration Checklist

- [x] Module created
- [x] All 12 metrics implemented
- [x] Ratings system implemented
- [x] Efficiency score calculated
- [x] Vietnamese labels provided
- [x] Error handling for missing data
- [x] Documentation created
- [x] Test script run successfully
- [x] Package init file updated

## Next Steps for Integration

1. Import in your main webapp module
2. Add aviation analysis route/handler
3. Create HTML template for displaying results
4. Add database queries for aviation companies
5. Test with real airline data (Vietnam Airlines, Vietjet, Bamboo Airways)

## Vietnamese Airlines to Test

- **Vietnam Airlines (HVN)**: National carrier, full service
- **Vietjet Air (VJC)**: LCC, rapid expansion
- **Bamboo Airways**: Regional/hybrid service

## Notes

- All monetary values in VND
- Percentages stored as numbers (not decimals)
- Ratings use underscores instead of spaces
- Module is self-contained, no external dependencies
