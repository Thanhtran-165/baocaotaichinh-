# Valuation Analysis - Quick Reference

## API Endpoint
```
GET /api/valuation/{symbol}?year=2024
```

## Response Structure
```json
{
  "symbol": "VCB",
  "year": 2024,
  "industry": "Ngân hàng",
  "peg_ratio": {
    "value": 1.5,
    "rating": "cheap",
    "description": "Khá rẻ - Định giá hợp lý",
    "earnings_growth_rate": 12.5,
    "pe_used": 18.75
  },
  "pe_percentile": {
    "current": 18.75,
    "p5": 8.2, "p25": 12.5, "p50": 15.8, "p75": 22.3, "p95": 28.9
  },
  "pb_percentile": {
    "current": 2.1,
    "p5": 0.8, "p25": 1.2, "p50": 1.8, "p75": 2.5, "p95": 3.2
  },
  "valuation_summary": {
    "pe_vs_industry": {"company": 18.75, "industry": 15.2, "status": "expensive"},
    "pb_vs_industry": {"company": 2.1, "industry": 2.3, "status": "cheaper"},
    "overall": "fair"
  }
}
```

## Files Changed

### Created
- `/webapp/analysis/valuation_analysis.py` - Backend analysis module
- `/webapp/static/js/valuation_analysis.js` - Frontend rendering functions
- `/webapp/static/css/valuation_analysis.css` - UI styles

### Modified
- `/webapp/app.py` - Added `/api/valuation/{symbol}` endpoint
- `/webapp/static/js/app.js` - Added API call and render trigger
- `/webapp/templates/index.html` - Added Valuation Analysis card section

## PEG Rating Scale

| PEG | Rating | Vietnamese |
|-----|--------|------------|
| < 1.0 | very_cheap | Rẻ - Định giá hấp dẫn |
| 1.0-2.0 | cheap | Khá rẻ - Định giá hợp lý |
| 2.0-3.0 | fair | Hợp lý - Định giá công bằng |
| > 3.0 | expensive | Đắt - Định giá cao |

## Valuation Status

| Status | Vietnamese |
|--------|------------|
| undervalued | Định giá thấp - Tiềm năng tăng trưởng |
| fair | Định giá hợp lý - Giá công bằng |
| overvalued | Định giá cao - Cần thận trọng |

## UI Components

### 1. PEG Ratio Section
- Large PEG value display
- Color-coded rating badge
- Earnings growth rate and P/E details
- Visual scale showing valuation ranges

### 2. Historical Percentile Section
- P/E percentile chart with current position
- P/B percentile chart with current position
- P5, P25, P50, P75, P95 distribution values

### 3. Industry Comparison Section
- Table comparing company vs industry
- Status badges (Rẻ hơn/Đắt hơn/Tương đương)
- Overall valuation assessment badge

## Colors

### PEG Ratings
- 🟢 Green: Very Cheap (< 1.0)
- 🟡 Light Green: Cheap (1.0-2.0)
- 🟠 Yellow: Fair (2.0-3.0)
- 🔴 Red: Expensive (> 3.0)

### Status Badges
- 🟢 Green: Cheaper/Rẻ hơn
- 🔴 Red: Expensive/Đắt hơn
- 🟡 Yellow: Similar/Tương đương

## Frontend Functions

### `renderValuationAnalysis(symbol, year)`
Main function to render valuation analysis card.

### `renderPercentileChart(label, percentileData)`
Renders historical percentile visualization.

### `renderIndustryComparisonRow(label, comparison)`
Renders a single row in industry comparison table.

### `getOverallValuationText(status)`
Returns Vietnamese description for valuation status.

## Backend Functions

### `analyze_valuation(db_path, symbol, year)`
Main analysis function. Returns complete valuation analysis.

### `calculate_cagr(values, years)`
Calculates Compound Annual Growth Rate.

### `calculate_percentiles(historical_values)`
Calculates P5, P25, P50, P75, P95 percentiles.

### `get_peg_rating(peg_ratio)`
Returns rating and description for PEG value.

### `compare_valuation(company_value, industry_value)`
Compares company metric to industry average.

## Data Requirements

- `financial_ratios` table: P/E, P/B, P/S, EV/EBITDA
- `income_statement` table: 5-year net profit history
- `stock_industry` table: Industry classification
- Minimum 2 years of profit data for CAGR calculation
- 5 years of historical data for percentile calculation

## Error Handling

- Negative P/E: PEG not calculated
- Negative growth: PEG not meaningful
- Insufficient data: Returns null values
- No industry peers: Industry comparison returns null
- Database connection errors: HTTP 500 response

## Testing Checklist

- [ ] High P/E company (PEG calculation)
- [ ] Negative earnings company (error handling)
- [ ] Company with 5+ years history (percentiles)
- [ ] Company with limited history (edge case)
- [ ] Industry with many peers (comparison)
- [ ] Industry with few peers (edge case)
- [ ] Mobile responsiveness
- [ ] Loading states
- [ ] Error messages
