# UI Fixes Needed - Prioritized by Impact

## Critical Issues (Must Fix)

### 1. Trend Chart Benchmark - Flat Line Issue
**Location:** `webapp/static/js/app.js:695` (loadTrendCharts function)
**Problem:** Industry benchmark is displayed as a flat horizontal line across all years
**Impact:** HIGH - Misleading visualization, implies industry average hasn't changed over time
**Root Cause:** API.getIndustryBenchmark() returns only the latest year's median, not historical data per year
**Current Code:**
```javascript
// Line 709-710: Gets single median value
const industryRoe = industryBenchmark?.statistics?.roe?.median || null;

// Line 311-312: Creates flat line
const industryData = new Array(labels.length).fill(industryAverage);
```
**Fix Required:**
- Option A: Create new API endpoint `/api/financials/{symbol}/history/benchmark` to return benchmark per year
- Option B: Fetch benchmark for each year individually (multiple API calls)
- Option C: Remove benchmark line if only 1 year of data available, show as single point instead
**Recommendation:** Option A - Create efficient backend endpoint to return historical benchmarks in one call

### 2. Missing Data Tooltip Enhancement
**Location:** All trend charts
**Problem:** No specific tooltip when data is missing for a year
**Impact:** MEDIUM - Users confused by gaps in lines
**Current State:** spanGaps: false already implemented (line 291, 2246)
**Fix Required:** Add custom tooltip callback to show "Không có dữ liệu năm này" for null values
**Example:**
```javascript
callbacks: {
  label: function(context) {
    if (context.parsed.y === null) {
      return 'Không có dữ liệu năm này';
    }
    // ... existing logic
  }
}
```

## Medium Priority Issues

### 3. Unit Labels Inconsistency
**Location:** Various charts
**Problem:** Some charts lack proper unit labels in tooltips/axes
**Impact:** MEDIUM - Users unsure what units values are in
**Examples Found:**
- ✅ GOOD: createTrendChart has percentage formatting (line 402: `callback: value => (value * 100).toFixed(1) + '%'`)
- ✅ GOOD: renderMetricDetailChart has unit handling (line 2218-2227)
- ⚠️ CHECK: Working capital charts show "ngày" (line 76, 93)
- ⚠️ CHECK: CAGR charts show "%" but need verification
**Fix Required:** Audit all chart types to ensure consistent unit display

### 4. as_of_year Indicator Missing
**Location:** Company detail view, trend charts
**Problem:** Charts don't clearly show what year data is "as of"
**Impact:** MEDIUM - Users don't know if data is current or stale
**Current State:** Year is shown in page title but not on individual charts
**Fix Required:** Add subtitle or watermark to each chart showing "Dữ liệu đến năm 2024"

### 5. Peer Count Display
**Location:** Percentile ranking section (line 2933)
**Problem:** Peer count shown but not consistently across all comparison views
**Impact:** LOW-MEDIUM - Users don't know sample size for comparisons
**Current State:** Shows "X công ty cùng ngành" in percentile section (line 2933)
**Fix Required:** Add peer_count to all benchmark/comparison displays

## Low Priority Issues

### 6. Chart Color Consistency
**Location:** Various chart types
**Problem:** Some metrics use different colors in different views
**Impact:** LOW - Visual inconsistency
**Examples:**
- CHART_COLORS object defined but not used consistently
- Good=green, Bad=red pattern mostly followed
**Fix Required:** Standardize color mapping in CHART_COLORS constant

### 7. Mobile Responsiveness
**Location:** All charts
**Problem:** Charts use fixed dimensions (e.g., line 2204-2207: `ctx.width = 650`)
**Impact:** LOW - Charts may not fit well on small screens
**Current State:** responsive: false set to prevent expansion loops (line 335)
**Fix Required:** Implement proper responsive sizing with maxWidth

### 8. Accessibility Enhancements
**Location:** All charts
**Problem:** ARIA labels present but could be more descriptive
**Impact:** LOW - Better screen reader support
**Current State:** Basic ARIA labels added (line 278, 2232)
**Fix Required:** Add more detailed descriptions including trends and comparisons

## Verification Tasks (Phase 5 Completeness)

### 9. Verify spanGaps Implementation
**Status:** ✅ DONE - Found in multiple locations:
- Line 291: `spanGaps: false` in createTrendChart
- Line 2246: `spanGaps: false` in renderMetricDetailChart
**Action:** No fix needed, verified correct

### 10. Verify Missing Data Display
**Status:** ⚠️ PARTIAL - Null values preserved but tooltips not enhanced
**Action:** See item #2 above

## Not an Issue

### Chart.js Responsive Loop
**Status:** ✅ RESOLVED - Fixed in Phase 5
**Solution:** `responsive: false` with explicit dimensions (line 335, 2272)

---

## Implementation Priority Order

1. **Implement historical benchmark API** (Critical - enables proper trend comparison)
2. **Fix trend chart to use per-year benchmark** (Critical - fixes misleading visualization)
3. **Add missing data tooltips** (Medium - improves UX)
4. **Add as_of_year indicator** (Medium - improves clarity)
5. **Audit unit labels across all charts** (Medium - consistency)
6. **Standardize peer count display** (Low - improves context)
7. **Mobile responsiveness improvements** (Low - nice to have)
8. **Accessibility enhancements** (Low - compliance)

---

## Testing Checklist

After implementing fixes, verify:

- [ ] Trend chart shows benchmark as line chart with points, not flat line
- [ ] If only 1 year of benchmark, show as single point, not line across all years
- [ ] Missing data years show gap with tooltip "Không có dữ liệu năm này"
- [ ] All charts have unit labels in tooltips and/or y-axis
- [ ] All comparison views show peer count
- [ ] Charts display as_of_year clearly
- [ ] Charts work on mobile devices
- [ ] Screen readers can describe chart content
