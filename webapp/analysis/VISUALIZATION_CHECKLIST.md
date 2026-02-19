# Visualization Checklist

## Required Elements for Every Chart
- [ ] Unit labels on axes (%, tỷ VND, days, ratio)
- [ ] Period label (year, quarter, date range)
- [ ] as_of_year indicator
- [ ] peer_count and coverage% for comparisons
- [ ] Missing data handling (gaps, not zeros)
- [ ] Benchmark series per year (not flat line)

## Bar Charts
- [ ] Clear category labels
- [ ] Value labels on bars or hover
- [ ] Consistent color coding (good=green, bad=red)

## Line Charts (Trend)
- [ ] Time axis with proper date formatting
- [ ] spanGaps: false to show gaps for missing data
- [ ] Multiple series legend
- [ ] Benchmark per-year, not flat line

## Scatter Plots
- [ ] X and Y axis labels with units
- [ ] Quadrant labels (high/low, good/bad)
- [ ] Company position clearly marked
- [ ] Peer points visible

## Comparison Tables
- [ ] Direction indicator (↑ tốt / ↓ tốt)
- [ ] N/A for invalid values with reason
- [ ] Peer count displayed
- [ ] Highlight best/worst in category

## Special Visualizations

### Percentile Charts (Valuation)
- [ ] Current value clearly marked
- [ ] Distribution buckets (p5, p25, p50, p75, p95) visible
- [ ] Color coding for position (low/good, high/bad)
- [ ] N/A handling for missing historical data

### DuPont Waterfall Charts
- [ ] Component labels with formulas
- [ ] Color coding by component type
- [ ] Total ROE clearly displayed
- [ ] Contribution percentages shown

### Working Capital Charts
- [ ] Days unit displayed ("ngày")
- [ ] CCC formula breakdown shown
- [ ] Component ratings (Tốt/Khá/Cần cải thiện)
- [ ] Color coding by efficiency level

### CAGR Charts
- [ ] Percentage format with % symbol
- [ ] Time period clearly stated (X năm)
- [ ] Color coding (positive=green, negative=red)
- [ ] N/A for insufficient data

## Data Quality Display
- [ ] Show "Không có dữ liệu" for missing values (not 0)
- [ ] Tooltip for gaps: "Không có dữ liệu năm này"
- [ ] Never connect line across missing years
- [ ] Display data coverage percentage

## Accessibility
- [ ] ARIA labels for all charts
- [ ] Keyboard navigation support
- [ ] Color contrast ratios met
- [ ] Screen reader friendly descriptions

## Responsive Design
- [ ] Charts resize properly on mobile
- [ ] Fixed dimensions to prevent responsive distortion
- [ ] Touch-friendly on mobile devices
- [ ] Scrollable tables on small screens

## Performance
- [ ] Chart instances properly destroyed
- [ ] No memory leaks from old charts
- [ ] Lazy loading for off-screen charts
- [ ] Efficient data fetching (parallel where possible)
