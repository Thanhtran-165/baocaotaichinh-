# Industry Benchmark - Usage Examples

## API Response Examples

### Example 1: Banking Sector (VCB)
```bash
curl http://localhost:8000/api/industry/benchmark/VCB
```

**Response:**
```json
{
  "symbol": "VCB",
  "industry": "Ngân hàng",
  "metrics": {
    "roe": {
      "avg": 0.156,
      "min": 0.089,
      "max": 0.234,
      "count": 25
    },
    "net_profit_margin": {
      "avg": 0.289,
      "min": 0.156,
      "max": 0.412,
      "count": 25
    },
    "debt_to_equity": {
      "avg": 8.45,
      "min": 5.2,
      "max": 12.8,
      "count": 25
    }
  }
}
```

### Example 2: Steel Industry (HPG)
```bash
curl http://localhost:8000/api/industry/benchmark/HPG
```

**Response:**
```json
{
  "symbol": "HPG",
  "industry": "Thép",
  "metrics": {
    "roe": {
      "avg": 0.182,
      "min": 0.045,
      "max": 0.289,
      "count": 8
    },
    "net_profit_margin": {
      "avg": 0.124,
      "min": 0.034,
      "max": 0.198,
      "count": 8
    }
  }
}
```

## Frontend Usage

### Basic Chart with Industry Average
```javascript
// Fetch data
const [history, industryBenchmark] = await Promise.all([
  API.getFinancialHistory('VCB', 'roe,net_profit_margin', 5),
  API.getIndustryBenchmark('VCB')
]);

// Extract industry average
const industryRoe = industryBenchmark?.metrics?.roe?.avg;

// Create chart with industry comparison
createTrendChart(
  'chartROE',
  ['2020', '2021', '2022', '2023', '2024'],
  [0.145, 0.158, 0.162, 0.171, 0.183],
  'ROE',
  '#3b82f6',
  industryRoe  // Industry average: 0.156
);
```

### Chart Without Industry Average (Backward Compatible)
```javascript
// Works without industry data
createTrendChart(
  'chartROE',
  ['2020', '2021', '2022'],
  [0.145, 0.158, 0.162],
  'ROE',
  '#3b82f6'
  // No industry average - chart still works
);
```

## Visual Comparison

### Before Implementation
- Only shows company's ROE trend over time
- No context for whether the values are good or bad
- User must manually research industry averages

### After Implementation
- Shows company's ROE trend (solid blue line)
- Shows industry average (dashed orange line)
- Immediate visual feedback: above line = good, below = needs improvement
- Hover tooltip shows exact values for comparison

## Chart Appearance

```
ROE Trend Chart
├─────────────────────────────────────
│ ▲                                    │
│ │        ┌─────────● (Company: 18.3%)│
│ │       │                              │
│ │       ● (Company: 17.1%)           │
│ │      │                               │
│ │   ───●────── (Industry: 15.6%)─────│ Dashed orange line
│ │      │                               │
│ │     ● (Company: 14.5%)              │
│ │                                    │
│ └─────────────────────────────────────→
│    2020    2021    2022    2023    2024
└─────────────────────────────────────

Legend:
● Company (solid blue)
──────── Trung bình ngành (dashed orange)
```

## SQL Query Explanation

The backend uses SQL aggregation to calculate industry averages:

```sql
SELECT AVG(fr.roe) as avg_val,
       MIN(fr.roe) as min_val,
       MAX(fr.roe) as max_val,
       COUNT(fr.roe) as count
FROM financial_ratios fr
JOIN stock_industry si ON fr.symbol = si.ticker
WHERE si.icb_name3 = 'Ngân hàng'
  AND fr.roe IS NOT NULL
  AND fr.quarter IS NULL
  AND fr.year = 2024
```

This query:
1. Joins financial ratios with industry classification
2. Filters by industry name
3. Only includes annual data (quarter IS NULL)
4. Uses latest year (2024)
5. Calculates average, min, max, and count

## Performance Considerations

### Parallel API Calls
```javascript
// Good: Parallel execution
const [history, benchmark] = await Promise.all([
  API.getFinancialHistory(symbol),
  API.getIndustryBenchmark(symbol)
]);

// Avoid: Sequential execution (slower)
const history = await API.getFinancialHistory(symbol);
const benchmark = await API.getIndustryBenchmark(symbol);
```

### Caching Strategy
Industry benchmarks could be cached since they don't change frequently:
- Cache key: `industry_benchmark_{industry_name}_{year}`
- Cache duration: 1 hour or 1 day
- Invalidate when new financial data is imported

## Error Handling

### Missing Industry Data
```javascript
// Frontend gracefully handles missing data
const benchmark = await API.getIndustryBenchmark(symbol)
  .catch(() => null);  // Returns null on error

if (benchmark && benchmark.metrics?.roe?.avg) {
  // Use industry average
  createTrendChart(canvasId, labels, data, label, color, benchmark.metrics.roe.avg);
} else {
  // Create chart without industry comparison
  createTrendChart(canvasId, labels, data, label, color);
}
```

### Company Without Industry
```json
{
  "symbol": "UNKNOWN",
  "industry": null,
  "metrics": {}
}
```
Frontend treats this as missing data and shows chart without industry line.

## Future Enhancements

### 1. Industry Percentile Ranking
```javascript
{
  "metrics": {
    "roe": {
      "avg": 0.156,
      "percentile": 78,  // Company is in top 22%
      "rank": 5,         // 5th best out of 25 companies
      "total": 25
    }
  }
}
```

### 2. Industry Range Visualization
Add shaded area showing industry min-max range:
```javascript
datasets: [
  { label: 'Company', data: companyData, borderColor: 'blue' },
  { label: 'Industry Avg', data: avgLine, borderColor: 'orange', borderDash: [5,5] },
  {
    label: 'Industry Range',
    data: [minArray, maxArray],
    backgroundColor: 'rgba(249, 115, 22, 0.1)',
    fill: true
  }
]
```

### 3. Dynamic Coloring Based on Performance
```javascript
const companyRoe = 0.183;
const industryRoe = 0.156;
const lineColor = companyRoe >= industryRoe ? '#22c55e' : '#ef4444';
// Green if above industry, red if below
```
