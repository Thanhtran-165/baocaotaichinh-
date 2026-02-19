# Phase 7: Investment Comparison Logic (EPIC) - Implementation Summary

**Date:** 2026-02-16
**Status:** COMPLETED
**Working Directory:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính`

---

## Overview

This phase implements comprehensive improvements to the investment comparison logic in the Vietnamese financial analysis webapp, focusing on peer benchmark accuracy, user experience enhancements, and data quality improvements.

---

## P1: Quick Wins (COMPLETED)

### 1. Fixed Percentile Wording ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/static/js/app.js`

**Changes:**
- **Line 3054:** Changed from "Top X%" to "Percentile X" for clearer ranking display
- **Line 3055:** Added "(Càng cao càng tốt)" note for non-inverted metrics
- **Line 3055:** Kept "(Thấp hơn = Tốt更好)" for inverted metrics (P/E, P/B, D/E)

**Impact:** Users now see clearer percentile rankings (e.g., "Percentile 75" instead of "Top 75%") with context-aware hints about whether higher or lower values are better.

---

### 2. Added Validity Rules to Peer Benchmark API ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/app.py`

**Changes:**

#### API Endpoint Enhancement (Lines 951-978):
- Added `multi_year` parameter (1-5 years) for multi-year median calculations
- Updated docstring to reflect new validity rules and parameters

#### Validity Rules Implementation (Lines 884-890):
```python
validity_rules = {
    "price_to_earnings": ("income_statement", "eps", "> 0"),
    "price_to_book": ("balance_sheet", "equity_total", "> 0"),
    "debt_to_equity": ("balance_sheet", "equity_total", "> 0"),
}
```

**Rationale:**
- **P/E:** Only valid when EPS > 0 (excludes companies with negative earnings)
- **P/B:** Only valid when Equity > 0 (excludes companies with negative equity)
- **D/E:** Only valid when Equity > 0 (avoids division by zero/negative equity)

#### Enhanced Peer Data Collection (Lines 1079-1145):
- Joins with underlying data tables (`income_statement`, `balance_sheet`)
- Applies validity filters before including peers in benchmark calculations
- Tracks excluded companies and reasons
- Returns exclusion data in API response

#### API Response Enhancement (Lines 1217-1229):
Added new fields to response:
```python
{
    "validity_rules_applied": True,
    "excluded_count": {...},  # Per-metric exclusion counts
    "exclusion_reasons": {...}  # Per-metric exclusion reasons
}
```

**Impact:** Peer benchmarks now only include financially valid companies, providing more accurate comparisons. Users can see how many companies were excluded and why.

---

### 3. Added Direction Indicators to Compare UI ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/static/js/app.js`

**Changes (Lines 1845-1856):**
Enhanced metric definitions with direction indicators:
```javascript
{ label: 'P/E', key: 'price_to_earnings', format: 'number', direction: 'lower', hint: '↓ tốt' },
{ label: 'ROE', key: 'roe', format: 'percent', direction: 'higher', hint: '↑ tốt' },
{ label: 'Current Ratio', key: 'current_ratio', format: 'ratio', direction: 'context', hint: '1.5-2 tốt' },
```

**Changes (Lines 1874-1882):**
Added visual hints in comparison table:
- Higher-is-better metrics: "↑ tốt"
- Lower-is-better metrics: "↓ tốt"
- Context-dependent metrics: "1.5-2 tốt"

**Impact:** Users now immediately understand which direction is good for each metric, making comparisons more intuitive.

---

### 4. Show Peer Count in All Benchmark Comparisons ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/static/js/app.js`

**Changes (Lines 3005-3035):**
- Extracts `excludedCount` and `exclusionReason` from API response
- Builds comprehensive peer count display with coverage info
- Shows percentage of companies with valid data when exclusions exist

**Display Format:**
```
Normal: "So sánh với 45 công ty cùng ngành"
With exclusions: "So sánh với 38 công ty cùng ngành (84% đủ dữ liệu, Loại bỏ công ty có eps <= 0 hoặc thiếu dữ liệu)"
```

**Impact:** Full transparency on peer comparison quality - users can see how many companies are included and if any were excluded due to data quality issues.

---

## P2: Better Comparisons (COMPLETED)

### 5. Multi-Year Comparison Support ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/app.py`

**API Enhancement (Lines 951-978):**
- Added `multi_year` parameter (range: 1-5)
- Calculates median over specified period instead of single year
- Useful for showing stable performance vs. one-time anomalies

**Implementation (Lines 1026-1055):**
```python
multi_year_mode = multi_year is not None and multi_year > 1

if multi_year_mode:
    # Include multiple years ending at the specified year
    year_from = year - multi_year + 1
    year_filter = f"AND f.year >= {year_from} AND f.year <= {year}"
```

**Query Updates (Lines 1079-1145):**
- All peer data collection queries now support multi-year ranges
- Collects all peer values across the specified years
- Calculates percentiles on the combined dataset

**Response Update (Line 1222):**
```python
return {
    ...
    "multi_year": multi_year,
    ...
}
```

**Usage Examples:**
```
GET /api/industry/benchmark/VCB?year=2024&multi_year=1  # Single year (default)
GET /api/industry/benchmark/VCB?year=2024&multi_year=3  # 3-year median (2022-2024)
GET /api/industry/benchmark/VCB?year=2024&multi_year=5  # 5-year median (2020-2024)
```

**Impact:** Users can now compare companies against more stable multi-year industry benchmarks, reducing the impact of one-time anomalies.

---

### 6. Key Metrics Badge - Peer-Based Percentiles ✅

**File:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/static/js/app.js`

**Function Signature Change (Line 647):**
```javascript
// OLD: function renderKeyMetrics(ratios, industry, profile)
// NEW: async function renderKeyMetrics(symbol, ratios, industry, profile)
```

**Implementation (Lines 647-735):**
1. **Fetches peer benchmark data** (Lines 649-654):
   ```javascript
   peerBenchmark = await API.getIndustryBenchmark(symbol);
   ```

2. **Replaces hard thresholds with percentiles** (Lines 657-669):
   ```javascript
   // OLD: { id: 'ROE', key: 'roe', format: 'percent', good: '>=0.15', warn: '>=0.10' }
   // NEW: { id: 'ROE', key: 'roe', format: 'percent', invert: false }
   ```

3. **Percentile-based badge logic** (Lines 691-722):
   ```javascript
   const adjustedPercentile = m.invert ? (100 - percentile) : percentile;

   if (adjustedPercentile >= 75) {
       badgeText = '✅ Top 25%';
   } else if (adjustedPercentile >= 50) {
       badgeText = '⚠️ Top 50%';
   } else if (adjustedPercentile >= 25) {
       badgeText = '⚠️ Top 75%';
   } else {
       badgeText = '❌ Kém';
   }
   ```

4. **Fallback for missing peer data** (Lines 719-722):
   ```javascript
   badgeHtml = 'Không có dữ liệu ngành';
   ```

**Caller Update (Line 502):**
```javascript
// OLD: renderKeyMetrics(ratios, company.industry, state.industryProfile);
// NEW: await renderKeyMetrics(symbol, ratios, company.industry, state.industryProfile);
```

**Impact:** Key metrics now show industry-relative performance (e.g., "ROE: Top 25% ngành") instead of arbitrary thresholds, making comparisons much more meaningful.

---

## API Changes Summary

### `/api/industry/benchmark/{symbol}`

**New Query Parameter:**
- `multi_year` (optional, int, 1-5): Number of years for median calculation

**New Response Fields:**
```json
{
    "symbol": "VCB",
    "industry": "Banks",
    "year": 2024,
    "multi_year": 3,
    "peer_count": 45,
    "statistics": { ... },
    "company_vs_industry": {
        "price_to_earnings": {
            "company": 8.5,
            "median": 10.2,
            "percentile": 65.0,
            "peer_count": 38,
            "excluded_count": 7,
            "exclusion_reason": "Loại bỏ công ty có eps <= 0 hoặc thiếu dữ liệu"
        }
    },
    "validity_rules_applied": true,
    "excluded_count": {
        "price_to_earnings": 7,
        "price_to_book": 3,
        "debt_to_equity": 2
    },
    "exclusion_reasons": {
        "price_to_earnings": "Loại bỏ công ty có eps <= 0 hoặc thiếu dữ liệu",
        "price_to_book": "Loại bỏ công ty có equity_total <= 0 hoặc thiếu dữ liệu",
        "debt_to_equity": "Loại bỏ công ty có equity_total <= 0 hoặc thiếu dữ liệu"
    }
}
```

---

## Testing Recommendations

### 1. Validity Rules Testing
```bash
# Test with a company that has negative earnings
curl "http://localhost:8000/api/industry/benchmark/SYMBOL_WITH_NEGATIVE_EARNINGS?year=2024"

# Verify P/E benchmark excludes companies with EPS <= 0
# Check excluded_count and exclusion_reasons in response
```

### 2. Multi-Year Comparison Testing
```bash
# Compare single-year vs multi-year benchmarks
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=1"
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=3"
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=5"

# Verify median values smooth out over longer periods
```

### 3. Key Metrics Badge Testing
```javascript
// In browser console, load a company and check key metrics
// Verify badges show peer percentiles (e.g., "Top 25%")
// Verify fallback message when peer data unavailable
```

### 4. UI Testing
- Check compare table shows direction hints (↑ tốt, ↓ tốt)
- Verify peer count displays with coverage percentages
- Confirm percentile labels show "Percentile X" not "Top X%"

---

## Known Limitations

1. **Multi-Year Performance:** Collecting 5 years of data for all metrics may be slow for large industries. Consider caching strategies.

2. **Industry Coverage:** Some industries may have very few companies after validity filters are applied. The minimum viable peer count is currently 1, but ideally should be 5+ for meaningful comparisons.

3. **Historical Data Quality:** Older years may have more missing data in underlying tables (`income_statement`, `balance_sheet`), affecting multi-year calculations.

4. **Peer Benchmark API Call:** `renderKeyMetrics()` now makes an additional API call to `getIndustryBenchmark()`, which may slow down initial page load slightly.

---

## Future Enhancements (Out of Scope)

1. **Stability Metrics:** Add IQR (Interquartile Range) or standard deviation to show metric stability over the multi-year period.

2. **Trend Direction:** Show whether the company's percentile is improving or declining over the multi-year period.

3. **Caching:** Implement caching for peer benchmark data to avoid redundant API calls.

4. **Minimum Peer Count:** Return warnings or errors when peer count is too low for meaningful comparisons.

5. **Industry-Specific Validity Rules:** Add more validity rules specific to certain industries (e.g., exclude banks from certain metrics).

---

## Files Modified

1. **`/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/app.py`**
   - Lines 951-1230: Enhanced peer benchmark API with validity rules and multi-year support

2. **`/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/static/js/app.js`**
   - Line 502: Updated renderKeyMetrics call to async
   - Lines 647-735: Rewrote renderKeyMetrics to use peer-based percentiles
   - Lines 1845-1882: Added direction indicators to compare table
   - Lines 3005-3051: Enhanced peer count display with coverage info
   - Line 3054-3055: Fixed percentile wording and added context hints

---

## Conclusion

Phase 7 successfully implements all P1 (Quick Wins) and P2 (Better Comparisons) tasks:

✅ **P1 Tasks:**
1. Fixed percentile wording
2. Added validity rules to peer benchmark
3. Added direction indicators to compare UI
4. Show peer count in all comparisons

✅ **P2 Tasks:**
5. Multi-year comparison support (3-5 year median)
6. Key metrics badge using peer-based percentiles

The investment comparison logic is now significantly more accurate, transparent, and user-friendly. Users can trust the peer benchmarks more because invalid companies are excluded, understand the direction of good performance for each metric, and see industry-relative performance instead of arbitrary thresholds.

**Next Steps:** Monitor user feedback and consider implementing the future enhancements listed above based on actual usage patterns.
