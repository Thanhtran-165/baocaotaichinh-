# Core Analysis Engine - Reference Guide

## Overview

The Core Analysis Engine provides fundamental financial analysis methods that apply to ALL industries. It's the foundation for the Vietnamese financial analysis webapp.

## File Location

```
/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/core_analysis.py
```

## Usage

### Option 1: Using the CoreAnalysisEngine Class

```python
from webapp.analysis import CoreAnalysisEngine

# Initialize with financial data
engine = CoreAnalysisEngine(
    financial_ratios=financial_ratios_dict,
    balance_sheet=balance_sheet_dict,
    income_statement=income_statement_dict,
    cash_flow=cash_flow_dict
)

# Generate comprehensive report
report = engine.generate_comprehensive_report()

# Or run individual analyses
piotroski = engine.calculate_piotroski_f_score()
altman = engine.calculate_altman_z_score(market_cap=1000000)
cagr = engine.calculate_cagr('revenue', years=3)
cash_quality = engine.calculate_cash_flow_quality_score()
working_capital = engine.calculate_working_capital_efficiency()
health_score = engine.calculate_overall_health_score()
```

### Option 2: Using the Convenience Function

```python
from webapp.analysis import analyze_core_financials

# Quick comprehensive analysis
report = analyze_core_financials(
    financial_ratios, 
    balance_sheet, 
    income_statement, 
    cash_flow,
    market_cap=1000000  # Optional
)
```

## Analysis Methods

### 1. Piotroski F-Score

**What it measures:** Financial health and strength (0-9 points)

**Criteria:**
- **Profitability (4 points):**
  - ROA > 0
  - CFO > 0
  - ROA improved vs last year
  - CFO > Net Income
- **Leverage (3 points):**
  - Debt/Assets decreased
  - Current Ratio improved
  - No new shares issued
- **Efficiency (2 points):**
  - Gross Margin improved
  - Asset Turnover improved

**Rating Scale:**
- 8-9: Very Strong (Rất mạnh)
- 6-7: Strong (Mạnh)
- 4-5: Average (Trung bình)
- 0-3: Weak (Yếu)

### 2. Altman Z-Score

**What it measures:** Bankruptcy risk prediction

**Formula:**
```
Z = 1.2×(WC/TA) + 1.4×(RE/TA) + 3.3×(EBIT/TA) + 
    0.6×(MV/BVD) + 1.0×(S/TA)
```

**Rating Scale:**
- Z > 2.99: Safe (An toàn)
- 1.81-2.99: Grey Zone (Vùng xám)
- Z < 1.81: Distress (Nguy hiểm)

### 3. CAGR Analysis

**What it measures:** Compound Annual Growth Rate

**Metrics:**
- Revenue CAGR
- Net Profit CAGR
- Total Assets CAGR
- Equity CAGR

**Periods:** 3-year, 5-year, 10-year

**Formula:**
```
CAGR = (End/Start)^(1/n) - 1
```

### 4. Cash Flow Quality Score

**What it measures:** Quality and sustainability of cash flows (0-100)

**Components:**
- OCF/Net Income ratio (ideal > 1.0)
- FCF/Net Income ratio
- OCF consistency (years with positive OCF)

**Scoring:**
- 80-100: Excellent (Rất tốt)
- 60-79: Good (Tốt)
- 40-59: Average (Trung bình)
- 20-39: Weak (Yếu)
- 0-19: Very Weak (Rất yếu)

### 5. Working Capital Efficiency

**What it measures:** Efficiency of working capital management

**Metrics:**
- **CCC (Cash Conversion Cycle):** DSO + DIO - DPO
- **DSO (Days Sales Outstanding):** Average collection period
- **DIO (Days Inventory Outstanding):** Average days to sell inventory
- **DPO (Days Payable Outstanding):** Average payment period to suppliers

**Rating Scale:**
- < 30 days: Excellent (Xuất sắc)
- 30-59 days: Good (Tốt)
- 60-89 days: Average (Trung bình)
- 90-119 days: Needs Improvement (Cần cải thiện)
- ≥ 120 days: Poor (Kém)

### 6. Overall Health Score

**What it measures:** Comprehensive financial health (0-100)

**Components:**
- **Profitability (30%):** ROE, ROA, Net Margin
- **Efficiency (25%):** Asset Turnover, Inventory Turnover
- **Leverage (25%):** Debt/Equity, Interest Coverage
- **Liquidity (20%):** Current Ratio, Quick Ratio

**Rating Scale:**
- 80-100: Very Strong (Rất mạnh)
- 60-79: Strong (Mạnh)
- 40-59: Average (Trung bình)
- 20-39: Weak (Yếu)
- 0-19: Very Weak (Rất yếu)

## Data Format

All methods expect data in this format:

```python
financial_ratios = {
    'roe': 15.5,                    # Return on Equity (%)
    'roa': 8.2,                     # Return on Assets (%)
    'net_profit_margin': 12.3,      # Net Profit Margin (%)
    'asset_turnover': 1.2,          # Asset Turnover ratio
    'inventory_turnover': 6.5,      # Inventory Turnover ratio
    'debt_to_equity': 0.8,          # Debt/Equity ratio
    'interest_coverage_ratio': 4.5, # Interest Coverage
    'current_ratio': 1.8,           # Current Ratio
    'quick_ratio': 1.2              # Quick Ratio
}

balance_sheet = {
    2023: {
        'total_assets': 1000000,
        'current_assets': 500000,
        'current_liabilities': 277777,
        'total_equity': 555555,
        'total_liabilities': 444445,
        'retained_earnings': 300000,
        'long_term_debt': 200000,
        'accounts_receivable': 150000,
        'inventory': 200000,
        'accounts_payable': 100000
    },
    2022: { ... }
}

income_statement = {
    2023: {
        'revenue': 1200000,
        'net_income': 147600,
        'gross_profit': 360000,
        'operating_income': 200000,
        'cost_of_goods_sold': 840000,
        'interest_expense': 30000,
        'tax_expense': 22400
    },
    2022: { ... }
}

cash_flow = {
    2023: {
        'operating_cash_flow': 180000,
        'capital_expenditure': -50000
    },
    2022: { ... }
}
```

## Output Format

All methods return dictionaries with:
- Scores and ratings
- Vietnamese labels (`vietnamese_rating`)
- English labels (`english_rating`)
- Detailed breakdowns
- Interpretations in Vietnamese

## Features

- **Graceful None handling:** Missing values don't crash the analysis
- **Vietnamese language support:** All labels and interpretations in Vietnamese
- **Detailed docstrings:** Comprehensive documentation for each method
- **Consistent output:** Standardized format across all methods

## Testing

A comprehensive test is included in the module. Run it with:

```python
python3 -c "
from webapp.analysis import CoreAnalysisEngine
# ... test code ...
"
```

## Integration with Industry-Specific Analysis

The Core Analysis Engine is designed to work alongside industry-specific analysis modules:

- `aviation_analysis.py`
- `retail_analysis.py`
- `realestate_analysis.py`
- `banking_analysis.py`
- `technology_analysis.py`
- `manufacturing_analysis.py`
- `pharmaceutical_analysis.py`
- `oilgas_analysis.py`
- `utilities_analysis.py`
- `insurance_analysis.py`

Use the core analysis first, then apply industry-specific analysis for deeper insights.

## Version

**Version:** 1.0.0  
**Author:** Core Analysis Engine  
**Last Updated:** 2025-02-15

## License

Part of the Vietnamese Financial Analysis Webapp project.
