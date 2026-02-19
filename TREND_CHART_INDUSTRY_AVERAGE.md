# Trend Charts with Industry Average Implementation

## Summary
Implemented industry average comparison lines on financial trend charts (ROE and Net Profit Margin) to help users compare company performance against industry benchmarks.

## Changes Made

### 1. Frontend (`/static/js/app.js`)

#### Added Industry Benchmark API Call
- Added `getIndustryBenchmark(symbol)` method to the API object
- Fetches industry average data from `/api/industry/benchmark/{symbol}`

#### Enhanced `createTrendChart()` Function
- Added optional `industryAverage` parameter
- When industry average is provided:
  - Adds a second dataset with dashed orange line (color: `rgba(249, 115, 22, 0.9)`)
  - Line style: `borderDash: [5, 5]` for dashed effect
  - No points on the line (cleaner appearance)
  - Shows legend with "Công ty" vs "Trung bình ngành" labels
- Enhanced tooltip to show both company and industry values when hovering

#### Updated `loadTrendCharts()` Function
- Fetches industry benchmark data in parallel with historical data using `Promise.all`
- Extracts industry averages for ROE and Net Profit Margin from `industryBenchmark.averages`
- Passes industry averages to `createTrendChart()` calls
- Gracefully handles missing industry data (charts work without it)

### 2. Backend (`/app.py`)

#### Existing API Endpoint: `/api/industry/benchmark/{symbol}`
The backend already had a comprehensive industry benchmark endpoint that:
- Retrieves company's industry classification from database
- Calculates average metrics across all companies in the same industry
- Returns statistics with percentile rankings for key metrics:
  - ROE (Return on Equity)
  - ROA (Return on Assets)
  - Net Profit Margin
  - Gross Margin
  - Debt to Equity
  - Current Ratio
  - Asset Turnover
  - P/E, P/B, EV/EBITDA (valuation metrics)
  - Inventory Turnover

**Actual Response Format:**
```json
{
  "symbol": "VCB",
  "industry": "Ngân hàng",
  "year": 2024,
  "peer_count": 25,
  "averages": {
    "roe": 0.156,
    "net_profit_margin": 0.289,
    "debt_to_equity": 8.45
  },
  "company_vs_industry": {
    "roe": {
      "company": 0.183,
      "industry": 0.156,
      "percentile": 78.5
    },
    "net_profit_margin": {
      "company": 0.312,
      "industry": 0.289,
      "percentile": 72.3
    }
  }
}
```

## Features

### Visual Design
- **Company Line**: Solid blue line with fill area under the curve
- **Industry Average**: Dashed orange horizontal line at the average value
- **Legend**: Shows "Công ty" (Company) and "Trung bình ngành" (Industry Average)
- **Tooltips**: Display both values when hovering over any point

### User Experience
- Industry comparison appears automatically when data is available
- Charts still work if industry data is missing (graceful degradation)
- No additional plugins required (uses standard Chart.js features)

### Technical Implementation
- Parallel API calls for better performance
- Optional parameter pattern (backward compatible)
- Error handling for missing data
- Uses existing comprehensive backend endpoint with percentile calculations

## Benefits

1. **Contextual Analysis**: Users can immediately see if a company is performing above or below industry average
2. **Quick Comparison**: No need to manually look up industry data
3. **Visual Clarity**: Dashed line makes it easy to distinguish company vs industry
4. **Historical Trends**: See if company is closing the gap or falling behind over time
5. **Percentile Rankings**: Backend provides detailed percentile information for future enhancements

## Future Enhancements

Potential improvements for later phases:
- Add more metrics (D/E, Current Ratio, etc.)
- Display percentile ranking on charts (e.g., "Top 25% in industry")
- Add industry benchmark to the metric detail modal
- Color-code the company line based on performance vs industry (green if above, red if below)
- Show industry range (min/max) as a shaded area
- Use the `company_vs_industry.percentile` data to show relative performance

## Testing

To test the implementation:
1. Navigate to any company detail page
2. Scroll to the trend charts section (ROE, Net Profit Margin)
3. Verify orange dashed line appears showing industry average
4. Hover over chart points to see both company and industry values in tooltip
5. Check legend displays "Công ty" and "Trung bình ngành" labels

## Files Modified

- `/webapp/static/js/app.js` - Frontend chart rendering and API calls
- `/webapp/app.py` - Backend already had industry benchmark endpoint (no changes needed)

## API Endpoint

**GET** `/api/industry/benchmark/{symbol}`

Returns comprehensive industry benchmark statistics for the given symbol's industry.

**Parameters:**
- `symbol` (path): Stock ticker symbol (e.g., VCB, HPG)
- `year` (query, optional): Year to analyze (defaults to latest available)

**Response:**
- `symbol`: The requested symbol
- `industry`: Industry name (e.g., "Ngân hàng")
- `year`: Year analyzed
- `peer_count`: Number of companies in the industry
- `averages`: Object containing industry average for each metric
- `company_vs_industry`: Detailed comparison with company value, industry average, and percentile ranking
