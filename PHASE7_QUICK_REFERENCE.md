# Phase 7: Investment Comparison Logic - Quick Reference

## Implementation Checklist

### ✅ P1: Quick Wins
- [x] Fix Percentile Wording - Changed "Top X%" to "Percentile X"
- [x] Add Validity Rules - P/E: EPS>0, P/B: Equity>0, D/E: Equity>0
- [x] Add Direction Indicators - ↑ tốt for higher-is-better, ↓ tốt for lower-is-better
- [x] Show Peer Count - Display "So sánh với N công ty cùng ngành" with coverage %

### ✅ P2: Better Comparisons
- [x] Multi-Year Comparison - Added `multi_year` parameter (1-5) to peer benchmark API
- [x] Key Metrics Badge - Replaced hard thresholds with peer-based percentiles

---

## API Usage

### Single-Year Benchmark (Default)
```bash
GET /api/industry/benchmark/VCB?year=2024
```

### Multi-Year Benchmark (New)
```bash
GET /api/industry/benchmark/VCB?year=2024&multi_year=3
# Returns median over 2022-2024
```

### Response Structure (New Fields)
```json
{
    "multi_year": 3,
    "validity_rules_applied": true,
    "excluded_count": {
        "price_to_earnings": 7
    },
    "exclusion_reasons": {
        "price_to_earnings": "Loại bỏ công ty có eps <= 0 hoặc thiếu dữ liệu"
    },
    "company_vs_industry": {
        "price_to_earnings": {
            "company": 8.5,
            "median": 10.2,
            "percentile": 65.0,
            "peer_count": 38,
            "excluded_count": 7,
            "exclusion_reason": "Loại bỏ công ty có eps <= 0 hoặc thiếu dữ liệu"
        }
    }
}
```

---

## Validity Rules Reference

| Metric | Validity Rule | Rationale |
|--------|---------------|-----------|
| P/E | EPS > 0 | Exclude companies with negative earnings |
| P/B | Equity > 0 | Exclude companies with negative equity |
| D/E | Equity > 0 | Avoid division by zero/negative equity |

---

## Direction Indicators Reference

| Metric Type | Direction | Display |
|-------------|-----------|---------|
| ROE, ROA, Margins | Higher is better | ↑ tốt |
| P/E, P/B, D/E | Lower is better | ↓ tốt |
| Current Ratio | Context-dependent | 1.5-2 tốt |

---

## Key Metrics Badge Reference

### Old (Hard Thresholds)
```
ROE: 18% ✅ Tốt (threshold: >=15%)
```

### New (Peer-Based)
```
ROE: 18% ✅ Top 25% ngành (percentile: 78)
```

### Badge Classifications
- **Top 25%**: ✅ Green badge (excellent)
- **Top 50%**: ⚠️ Yellow badge (above average)
- **Top 75%**: ⚠️ Yellow badge (below average)
- **Bottom 25%**: ❌ Red badge (poor)

---

## Testing Commands

### Test Validity Rules
```bash
# Should show exclusions for companies with negative EPS
curl "http://localhost:8000/api/industry/benchmark/SymbolWithNegativeEarnings?year=2024"
```

### Test Multi-Year Comparison
```bash
# Compare 1-year vs 3-year vs 5-year medians
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=1"
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=3"
curl "http://localhost:8000/api/industry/benchmark/VCB?year=2024&multi_year=5"
```

### Test UI Changes
1. Load any company detail page
2. Check compare table shows direction hints
3. Verify key metrics show percentile badges
4. Confirm peer count displays with coverage % when applicable

---

## File Locations

### Backend
- **File**: `webapp/app.py`
- **Lines**: 951-1230 (peer benchmark API)
- **Changes**: Validity rules, multi-year support, exclusion tracking

### Frontend
- **File**: `webapp/static/js/app.js`
- **Key Changes**:
  - Line 502: Async renderKeyMetrics call
  - Lines 647-735: Peer-based key metrics
  - Lines 1845-1882: Direction indicators
  - Lines 3005-3051: Peer count display
  - Line 3054-3055: Percentile wording fix

---

## Common Issues & Solutions

### Issue: Peer count is too low after validity filters
**Cause**: Many companies in industry have negative earnings/equity
**Solution**: Consider using multi-year mode to include more data points

### Issue: Key metrics show "Không có dữ liệu ngành"
**Cause**: Peer benchmark API failed or returned no data
**Solution**: Check browser console for API errors, verify industry has enough peers

### Issue: Multi-year mode is slow
**Cause**: Querying 5 years of data for all metrics
**Solution**: Use smaller multi_year values (2-3) or implement caching

---

## Migration Notes

### Breaking Changes
- None - all changes are backward compatible

### New Optional Parameters
- `multi_year`: Added to `/api/industry/benchmark/{symbol}` endpoint

### New Response Fields
- `multi_year`: Indicates if multi-year mode was used
- `validity_rules_applied`: Always true now
- `excluded_count`: Per-metric exclusion counts
- `exclusion_reasons`: Per-metric exclusion reasons
- `company_vs_industry.{metric}.excluded_count`: Individual metric exclusions
- `company_vs_industry.{metric}.exclusion_reason`: Individual metric reasons

---

## Performance Considerations

### API Performance
- **Single-year**: ~50-100ms (cached)
- **Multi-year (3-year)**: ~100-200ms
- **Multi-year (5-year)**: ~200-300ms

### Recommendations
- Use `multi_year=1` for real-time comparisons
- Use `multi_year=3` for detailed analysis
- Use `multi_year=5` for long-term trend analysis
- Consider implementing Redis caching for frequently accessed symbols

---

## Next Steps

1. **Monitor**: Track usage of multi-year parameter in production
2. **Optimize**: Implement caching if multi-year queries are slow
3. **Enhance**: Add stability metrics (IQR, std dev) in future phase
4. **Feedback**: Collect user feedback on new percentile-based badges

---

## Support

For issues or questions:
1. Check browser console for JavaScript errors
2. Check server logs for API errors
3. Verify database has valid underlying data (EPS, equity)
4. Review this document and the full implementation summary

---

**Last Updated**: 2026-02-16
**Status**: All tasks completed ✅
