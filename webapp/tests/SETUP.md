# Quick Start Guide - Financial Formula Unit Tests

## Installation

The test dependencies are already in your `requirements.txt`:
```
pytest>=7.0.0
pytest-cov>=7.0.0
pytest-html>=3.0.0
```

Install them:
```bash
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính"
pip install -r requirements.txt
```

Or install test dependencies separately:
```bash
pip install pytest pytest-cov pytest-html
```

## Running Tests

### Option 1: Using the Test Runner Script (Recommended)

```bash
# Navigate to webapp directory
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"

# Run all tests
python3 tests/run_tests.py

# Run with verbose output
python3 tests/run_tests.py -v

# Run specific test class
python3 tests/run_tests.py --class TestCashConversionCycle

# Run tests matching pattern
python3 tests/run_tests.py -k "ccc"

# List all available tests
python3 tests/run_tests.py --list

# Run with coverage report
python3 tests/run_tests.py --coverage

# Generate HTML test report
python3 tests/run_tests.py --report
```

### Option 2: Using pytest Directly

```bash
# Navigate to webapp directory
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"

# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test file
pytest tests/test_financial_formulas.py

# Run specific test class
pytest tests/test_financial_formulas.py::TestCashConversionCycle

# Run specific test method
pytest tests/test_financial_formulas.py::TestCashConversionCycle::test_ccc_basic_calculation

# Run with coverage
pytest tests/ --cov=analysis --cov-report=html

# Run tests matching pattern
pytest tests/ -k "ccc"
```

## Test Results

All 42 tests should pass:
- **7 tests** for Cash Conversion Cycle (CCC)
- **8 tests** for Free Cash Flow (FCF)
- **8 tests** for Altman Z-Score
- **9 tests** for Piotroski F-Score
- **6 tests** for Edge Cases
- **3 tests** for Formula Validation

## Test Coverage

The tests cover:

### 1. Cash Conversion Cycle (CCC = DSO + DIO - DPO)
- Basic calculations with known values
- Edge cases: zero revenue, zero COGS, negative values
- Missing data handling
- Rating system (Excellent, Good, Average, Needs Improvement, Poor)

### 2. Free Cash Flow (FCF = OCF - |CapEx|)
- Positive and negative CapEx conventions
- Zero CapEx scenarios
- Negative operating cash flow
- Quality score calculations (Excellent, Good, Average, Weak, Very Weak)

### 3. Altman Z-Score (5 components)
- All five components (X1-X5)
- Three zones: Safe (>2.99), Grey Zone (1.81-2.99), Distress (<1.81)
- Missing market cap handling
- Edge cases: zero assets, zero liabilities

### 4. Piotroski F-Score (9 criteria)
- Profitability (4 points): ROA > 0, CFO > 0, ROA improved, CFO > Net Income
- Leverage/Liquidity (3 points): Debt/Assets decreased, Current Ratio improved, No dilution
- Efficiency (2 points): Gross Margin improved, Asset Turnover improved
- Missing data scenarios
- UI-friendly aliases

## Interpreting Test Output

### Successful Run
```
============================== 42 passed in 0.14s ==============================
======================================================================
All tests passed!
======================================================================
```

### Failed Test
```
FAILED tests/test_financial_formulas.py::TestCashConversionCycle::test_ccc_basic_calculation
assert 36.5 == 40.0
```
This indicates the actual value (40.0) doesn't match the expected value (36.5).

### Error
```
ERROR collecting tests/test_financial_formulas.py
SyntaxError: invalid syntax
```
This indicates a code syntax error or import issue.

## Troubleshooting

### Import Errors
If you see `ModuleNotFoundError: No module named 'analysis'`:
```bash
# Make sure you're in the webapp directory
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"
```

### Pytest Not Found
```bash
# Install pytest
pip install pytest

# Or use python3 -m pytest instead
python3 -m pytest tests/
```

### Coverage Not Working
```bash
# Install pytest-cov
pip install pytest-cov
```

## Next Steps

1. **Run the tests**: `python3 tests/run_tests.py`
2. **Review test coverage**: `python3 tests/run_tests.py --coverage`
3. **Add new tests** when modifying financial formulas
4. **Integrate into CI/CD** pipeline for automated testing

## Test File Structure

```
webapp/tests/
├── __init__.py                      # Test package init
├── test_financial_formulas.py       # Main test file (42 tests)
├── run_tests.py                     # Test runner script
├── README.md                        # Detailed documentation
└── SETUP.md                         # This quick start guide
```

## Support

For detailed information, see `tests/README.md`.

## Summary

- **Total Tests**: 42 comprehensive unit tests
- **Test Framework**: pytest
- **Coverage**: CCC, FCF, Altman Z-Score, Piotroski F-Score
- **Status**: All tests passing
