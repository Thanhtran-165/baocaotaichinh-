# Retail Industry Analysis Module

## Overview

This module provides comprehensive financial analysis specifically designed for retail companies in the Vietnamese market. It calculates retail-specific metrics, rates performance against industry benchmarks, and provides an overall Retail Efficiency Score.

## Features

### 1. Gross Margin Analysis
- **Formula**: (Revenue - COGS) / Revenue
- **Segment Benchmarks**:
  - Electronics: 10-20%
  - Fashion: 30-50%
  - Grocery: 5-15%
  - Jewelry: 20-40%
  - General Retail: 15-25%
- **Rating**: Above industry average = Good

### 2. Inventory Turnover
- **Formula**: COGS / Average Inventory
- **Rating Scale**:
  - Excellent: > 8 times/year
  - Good: 5-8 times/year
  - Average: 3-5 times/year
  - Slow: < 3 times/year
- **Interpretation**: Higher is better for retail

### 3. Days Sales of Inventory (DSI)
- **Formula**: 365 / Inventory Turnover
- **Rating Scale**:
  - Excellent: < 45 days
  - Good: 45-75 days
  - Risk: > 75 days (obsolescence risk)
- **Interpretation**: Lower is better

### 4. Working Capital Efficiency
- **Formula**: (Current Assets - Current Liabilities) / Revenue
- **Rating Scale**:
  - Excellent: <-5% (strong supplier financing)
  - Good: -5% to 5%
  - Average: 5-15%
  - Poor: > 15%
- **Interpretation**: Lower or negative = more efficient (supplier-financed)

### 5. SG&A/Revenue Ratio
- **Formula**: (Selling + Admin Expenses) / Revenue
- **Rating Scale**:
  - Excellent: < 15%
  - Good: 15-25%
  - High: > 25%
- **Interpretation**: Lower is better (better cost control)

### 6. Net Margin Analysis
- **Formula**: Net Income / Revenue
- **Rating Scale**:
  - Excellent: > 5%
  - Good: 2-5%
  - Low: < 2%

### 7. Cash Conversion Cycle (CCC)
- **Formula**: DSO + DIO - DPO
- **Rating Scale**:
  - Excellent: < -15 days (negative CCC)
  - Good: -15 to 30 days
  - Average: 30-60 days
  - Poor: > 60 days
- **Interpretation**: Retail ideally has negative CCC (sell before paying suppliers)

### 8. Asset Turnover
- **Formula**: Revenue / Average Total Assets
- **Rating Scale**:
  - Excellent: > 2.0x
  - Good: > 1.5x
  - Average: > 1.0x
  - Low: < 1.0x

### 9. Same-Store Growth Proxy
- Revenue per unit of selling expenses trend
- Expansion assets proxy (leasehold improvements, equipment)
- Used when store count data is unavailable

## Retail Efficiency Score

The overall efficiency score is calculated using the following weights:

| Component | Weight | Metrics Included |
|-----------|--------|------------------|
| **Margin** | 30% | Gross Margin (15%), Net Margin (15%) |
| **Turnover** | 30% | Inventory Turnover (15%), Asset Turnover (15%) |
| **Cost Control** | 20% | SG&A/Revenue (10%), Operating Margin (10%) |
| **Cash Efficiency** | 20% | Working Capital (10%), CCC (10%) |

**Overall Rating Scale**:
- Excellent (Xuất sắc): 85-100 points
- Good (Tốt): 70-84 points
- Average (Trung bình): 50-69 points
- Needs Improvement (Cần cải thiện): < 50 points

## Usage

### Basic Usage

```python
from analysis.retail_analysis import analyze_retail

# Sample data
financial_ratios = {
    "operating_margin": 0.058,
    "days_sales_outstanding": 12.0,
    "days_payable_outstanding": 45.0,
}

balance_sheet = {
    "current_assets": 25000,
    "current_liabilities": 18000,
    "inventory": 8000,
    "inventory_previous": 7500,
    "total_assets": 35000,
    "total_assets_previous": 32000,
}

income_statement = {
    "revenue": 120000,
    "cost_of_goods_sold": 102000,
    "net_income": 2400,
    "selling_expense": 8000,
    "admin_expense": 2000,
}

# Perform analysis
result = analyze_retail(
    financial_ratios=financial_ratios,
    balance_sheet=balance_sheet,
    income_statement=income_statement,
    segment="electronics"  # Optional: electronics, fashion, grocery, jewelry, general
)

# Access results
print(f"Inventory Turnover: {result['inventory_metrics']['inventory_turnover']:.2f}x")
print(f"Overall Score: {result['efficiency_score']['total_score']}/100")
print(f"Rating: {result['efficiency_score']['overall_rating']}")
```

### Return Structure

The `analyze_retail()` function returns a dictionary with the following structure:

```python
{
    "segment": "electronics",
    "inventory_metrics": {
        "inventory_current": float,
        "inventory_previous": float,
        "average_inventory": float,
        "inventory_turnover": float,
        "days_sales_inventory": float,
        "rating": {...},
        "dsi_rating": {...}
    },
    "margin_metrics": {
        "gross_margin": float,
        "gross_margin_pct": float,
        "net_margin": float,
        "net_margin_pct": float,
        "operating_margin": float,
        "operating_margin_pct": float,
        "gross_margin_rating": {...},
        "net_margin_rating": {...},
        "operating_margin_rating": {...}
    },
    "working_capital_metrics": {
        "working_capital": float,
        "wc_efficiency_ratio": float,
        "wc_to_sales_pct": float,
        "is_supplier_financed": bool,
        "rating": {...}
    },
    "sga_metrics": {
        "selling_expense": float,
        "admin_expense": float,
        "sga_total": float,
        "sga_to_revenue": float,
        "sga_to_revenue_pct": float,
        "rating": {...}
    },
    "cash_conversion_metrics": {
        "dso": float,
        "dio": float,
        "dpo": float,
        "ccc": float,
        "is_negative_ccc": bool,
        "rating": {...}
    },
    "asset_turnover_metrics": {
        "total_assets": float,
        "total_assets_previous": float,
        "average_assets": float,
        "asset_turnover": float,
        "rating": {...}
    },
    "same_store_growth_proxy": {
        "revenue_per_selling_expense": float,
        "expansion_assets_proxy": float,
        "has_expansion_indicators": bool
    },
    "efficiency_score": {
        "total_score": int,
        "max_score": int,
        "overall_rating": str,
        "overall_rating_en": str,
        "components": {
            "margin": {...},
            "turnover": {...},
            "cost_control": {...},
            "cash_efficiency": {...}
        }
    }
}
```

## Data Requirements

### Required Fields (minimum viable analysis)

**Balance Sheet:**
- `current_assets` (or `total_current_assets`)
- `current_liabilities` (or `total_current_liabilities`)
- `inventory` (or `inventories`)

**Income Statement:**
- `revenue` (or `net_revenue`, `total_revenue`)

### Optional Fields (enhanced analysis)

**Financial Ratios:**
- `operating_margin` (or `ebit_margin`)
- `days_sales_outstanding` (or `dso`, `receivable_days`)
- `days_payable_outstanding` (or `dpo`, `payable_days`)

**Balance Sheet:**
- `inventory_previous` (for average inventory calculation)
- `total_assets_previous` (for average assets calculation)
- `leasehold_improvements` (for expansion proxy)

**Income Statement:**
- `cost_of_goods_sold` (or `cogs`, `cost_of_revenue`)
- `net_income` (or `net_profit`, `profit_after_tax`)
- `selling_expense` (or `selling_expenses`, `sales_marketing_expense`)
- `admin_expense` (or `administrative_expense`, `general_admin_expense`)

## Error Handling

The module is designed to handle missing data gracefully:

- Uses `None` for metrics that cannot be calculated
- Provides "N/A" ratings when data is insufficient
- Returns safe default values (0 or None) for missing fields
- All helper functions include `default` parameters

## Vietnamese Labels

All ratings and labels include Vietnamese translations:

- **Xuất sắc**: Excellent
- **Tốt**: Good
- **Trung bình**: Average
- **Thấp**: Low
- **Rủi ro**: Risk
- **Cần cải thiện**: Needs Improvement

## Integration with Webapp

To integrate this module into the webapp:

```python
from webapp.analysis import analyze_retail

@app.get("/api/analysis/{symbol}/retail")
def api_retail_analysis(symbol: str):
    # Fetch financial data from database
    financial_ratios = db.get_financial_ratios(symbol)
    balance_sheet = db.get_balance_sheet(symbol)
    income_statement = db.get_income_statement(symbol)

    # Perform retail analysis
    result = analyze_retail(
        financial_ratios=financial_ratios,
        balance_sheet=balance_sheet,
        income_statement=income_statement,
        segment="general"  # or detect from industry classification
    )

    return result
```

## Testing

Run the test script to verify functionality:

```bash
python3 test_retail_analysis.py
```

This will output a complete analysis for a sample electronics retailer and test missing data handling.

## Benchmarks

The benchmarks used in this module are tailored for the Vietnamese retail market:

- **Electronics**: Lower margins (10-20%) but higher volume
- **Fashion**: Higher margins (30-50%) with seasonal inventory
- **Grocery**: Very low margins (5-15%) with high turnover
- **Jewelry**: High margins (20-40%) with slow turnover
- **General**: Mixed retail (15-25%)

These benchmarks can be adjusted based on specific company characteristics or market conditions.

## License

This module is part of the Vietnamese Financial Analysis Webapp project.
