# Financial Formula Unit Tests - Summary

## Overview

Comprehensive unit test suite for key financial formulas in the Vietnamese financial analysis webapp. All tests use the **pytest** framework and validate formula correctness, edge cases, and error handling.

## Test Statistics

- **Total Tests**: 42
- **Status**: All Passing ✓
- **Execution Time**: ~0.05-0.17 seconds
- **Test Framework**: pytest 7.4.3

## File Locations

All test files are located at:
```
/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/tests/
```

### Files Created
1. **test_financial_formulas.py** - Main test file (42 tests)
2. **run_tests.py** - Test runner script with multiple options
3. **__init__.py** - Test package initialization
4. **README.md** - Detailed documentation
5. **SETUP.md** - Quick start guide
6. **TEST_SUMMARY.md** - This file

## Test Coverage

### 1. Cash Conversion Cycle (CCC = DSO + DIO - DPO)
**7 tests**
- ✓ Basic calculation with known values
- ✓ Zero revenue handling
- ✓ Zero COGS handling
- ✓ Negative values handling
- ✓ Missing data handling
- ✓ Excellent rating (< 30 days)
- ✓ Poor rating (≥ 120 days)

**Formula Validated**: `CCC = DSO + DIO - DPO`
- DSO = (Accounts Receivable / Revenue) × 365
- DIO = (Inventory / COGS) × 365
- DPO = (Accounts Payable / COGS) × 365

### 2. Free Cash Flow (FCF = OCF - |CapEx|)
**8 tests**
- ✓ Basic calculation with negative CapEx
- ✓ Positive CapEx convention
- ✓ Zero CapEx handling
- ✓ Negative operating cash flow
- ✓ Zero net income handling
- ✓ Missing data handling
- ✓ Excellent quality score (≥ 80 points)
- ✓ Weak quality score (< 40 points)

**Formula Validated**: `FCF = OCF - |CapEx|`
- Always subtracts absolute value of CapEx
- Handles both negative and positive CapEx conventions
- Quality score: OCF/NI (40 pts) + FCF/NI (30 pts) + Consistency (30 pts)

### 3. Altman Z-Score
**8 tests**
- ✓ Basic calculation with known values
- ✓ Individual component validation (X1-X5)
- ✓ Grey zone (1.81 ≤ Z ≤ 2.99)
- ✓ Distress zone (Z < 1.81)
- ✓ Zero total assets handling
- ✓ Missing market cap (uses equity approximation)
- ✓ Zero liabilities handling
- ✓ Missing data handling

**Formula Validated**: `Z = 1.2×X1 + 1.4×X2 + 3.3×X3 + 0.6×X4 + 1.0×X5`
- X1 = Working Capital / Total Assets
- X2 = Retained Earnings / Total Assets
- X3 = EBIT / Total Assets
- X4 = Market Cap / Total Debt (or Equity/Debt if market cap unavailable)
- X5 = Sales / Total Assets

**Zones**:
- Safe: Z > 2.99
- Grey Zone: 1.81 ≤ Z ≤ 2.99
- Distress: Z < 1.81

### 4. Piotroski F-Score
**9 tests**
- ✓ Perfect score (8-9/9)
- ✓ Profitability criteria (4 points)
- ✓ Leverage/Liquidity criteria (3 points)
- ✓ Efficiency criteria (2 points)
- ✓ Weak performance
- ✓ Zero ROA handling
- ✓ Missing shares data
- ✓ Missing previous year data
- ✓ No data scenario
- ✓ UI-friendly criteria aliases

**9 Criteria Validated**:
1. ROA > 0 (Return on Assets positive)
2. CFO > 0 (Positive Operating Cash Flow)
3. ROA improved (vs previous year)
4. CFO > Net Income (Accruals quality)
5. Debt/Assets decreased (Leverage improved)
6. Current Ratio improved (Liquidity improved)
7. No new shares issued (No dilution)
8. Gross Margin improved (vs previous year)
9. Asset Turnover improved (vs previous year)

**Ratings**: Very Strong (8-9), Strong (6-7), Average (4-5), Weak (0-3)

### 5. Edge Cases
**6 tests**
- ✓ None values handling
- ✓ Negative total assets (unusual but possible)
- ✓ Mixed positive/negative values
- ✓ Very large values (billions)
- ✓ Very small values (fractions)
- ✓ Column name aliases (DB schema compatibility)

### 6. Formula Validation
**3 tests**
- ✓ CCC formula correctness
- ✓ FCF formula correctness
- ✓ Altman Z-Score formula correctness

## How to Run Tests

### Quick Start
```bash
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"
python3 tests/run_tests.py
```

### With Options
```bash
# Verbose output
python3 tests/run_tests.py -v

# Specific test class
python3 tests/run_tests.py --class TestCashConversionCycle

# Pattern matching
python3 tests/run_tests.py -k "ccc"

# Coverage report
python3 tests/run_tests.py --coverage

# List all tests
python3 tests/run_tests.py --list

# HTML report
python3 tests/run_tests.py --report
```

### Using pytest Directly
```bash
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"

# All tests
pytest tests/ -v

# Specific test
pytest tests/test_financial_formulas.py::TestCashConversionCycle::test_ccc_basic_calculation

# With coverage
pytest tests/ --cov=analysis --cov-report=html
```

## Test Results Example

```
======================================================================
Running Financial Formula Unit Tests
======================================================================

tests/test_financial_formulas.py ....................................... [ 92%]
...                                                                      [100%]

============================== 42 passed in 0.05s ==============================
======================================================================
All tests passed!
======================================================================
```

## Key Features

### 1. Comprehensive Coverage
- Tests all major financial formulas
- Edge cases and boundary conditions
- Error handling and missing data

### 2. Real-world Scenarios
- Uses realistic financial data
- Tests both normal and unusual situations
- Validates industry-specific metrics

### 3. Data Quality
- Tests handling of None, zero, and negative values
- Validates column name aliases (DB schema compatibility)
- Ensures graceful degradation with missing data

### 4. Formula Validation
- Independent verification of formula correctness
- Manual calculation cross-checks
- Component-level validation

## Dependencies

Required packages (already in requirements.txt):
```
pytest>=7.0.0
pytest-cov>=7.0.0
pytest-html>=3.0.0
```

## Integration with Code

The tests validate the `CoreAnalysisEngine` class in:
```
webapp/analysis/core_analysis.py
```

Tested methods:
- `calculate_working_capital_efficiency()` - CCC, DSO, DIO, DPO
- `calculate_cash_flow_quality_score()` - FCF, quality metrics
- `calculate_altman_z_score()` - Altman Z-Score components
- `calculate_piotroski_f_score()` - F-Score criteria

## Best Practices Demonstrated

1. **Test Naming**: Clear, descriptive test names
2. **Test Organization**: Logical grouping by formula
3. **Assertion Style**: Using pytest.approx() for float comparisons
4. **Documentation**: Docstrings explaining test purpose
5. **Edge Cases**: Comprehensive boundary testing
6. **Error Handling**: Graceful failure testing

## Maintenance

When modifying financial formulas:
1. Run existing tests: `python3 tests/run_tests.py`
2. Add new tests for new functionality
3. Update test data if formulas change
4. Maintain >80% code coverage

## Continuous Integration

These tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run financial formula tests
  run: |
    cd webapp
    python3 tests/run_tests.py --coverage

- name: Upload coverage to Codecov
  uses: codecov/codecov-action@v2
  with:
    directory: ./webapp/htmlcov
```

## Conclusion

This test suite provides **comprehensive validation** of the core financial formulas used in the Vietnamese financial analysis webapp. All 42 tests pass successfully, ensuring formula correctness and robust error handling.

---

**Last Updated**: 2025-02-15
**Test Status**: All Passing ✓
**Coverage**: CCC, FCF, Altman Z-Score, Piotroski F-Score
