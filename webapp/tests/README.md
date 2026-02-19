# Financial Formula Unit Tests

Comprehensive unit tests for key financial formulas in the Vietnamese financial analysis webapp.

## Test Coverage

### 1. Cash Conversion Cycle (CCC)
- Formula: `CCC = DSO + DIO - DPO`
- Tests include:
  - Basic calculation with known values
  - Edge cases (zero revenue, zero COGS, negative values)
  - Missing data handling
  - Rating system (Excellent, Good, Average, Needs Improvement, Poor)

### 2. Free Cash Flow (FCF)
- Formula: `FCF = OCF - |CapEx|`
- Tests include:
  - Positive and negative CapEx conventions
  - Zero CapEx scenarios
  - Negative operating cash flow
  - Quality score calculations

### 3. Altman Z-Score
- Formula: `Z = 1.2×X1 + 1.4×X2 + 3.3×X3 + 0.6×X4 + 1.0×X5`
- Tests include:
  - All five components (X1-X5)
  - Three zones: Safe, Grey Zone, Distress
  - Missing market cap handling
  - Edge cases (zero assets, zero liabilities)

### 4. Piotroski F-Score
- 9 criteria across profitability, leverage, and efficiency
- Tests include:
  - Perfect score (9/9)
  - Individual criteria validation
  - Missing data scenarios
  - UI-friendly aliases

## Running the Tests

### Quick Start
```bash
# Run all tests
python run_tests.py

# Run with verbose output
python run_tests.py -v

# Run specific test class
python run_tests.py --class TestCashConversionCycle

# Run tests matching pattern
python run_tests.py -k "test_ccc"
```

### With Coverage Report
```bash
python run_tests.py --coverage
```
This generates:
- Terminal coverage summary
- HTML coverage report in `htmlcov/` directory

### Generate HTML Test Report
```bash
python run_tests.py --report
```
This generates `test_report.html` with detailed results.

### List All Available Tests
```bash
python run_tests.py --list
```

## Using pytest Directly

You can also use pytest directly:

```bash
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

## Test Structure

```
tests/
├── __init__.py                      # Test package init
├── test_financial_formulas.py       # Main test file
├── run_tests.py                     # Test runner script
└── README.md                        # This file
```

## Test Classes

### `TestCashConversionCycle`
Tests for Cash Conversion Cycle calculations (12 tests)

### `TestFreeCashFlow`
Tests for Free Cash Flow calculations (9 tests)

### `TestAltmanZScore`
Tests for Altman Z-Score calculations (10 tests)

### `TestPiotroskiFScore`
Tests for Piotroski F-Score calculations (12 tests)

### `TestEdgeCases`
Tests for edge cases and error handling (6 tests)

### `TestFormulaValidation`
Tests to validate formula correctness (3 tests)

## Total Test Count

**52 comprehensive unit tests** covering:
- Known input/output validation
- Edge cases (zero, negative, None values)
- Missing data handling
- Formula correctness validation

## Requirements

Install test dependencies:
```bash
pip install pytest pytest-cov pytest-html
```

Or use the project requirements:
```bash
pip install -r requirements.txt
```

## Continuous Integration

These tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  run: |
    cd webapp
    python tests/run_tests.py --coverage

- name: Upload coverage
  uses: codecov/codecov-action@v2
  with:
    directory: ./webapp/htmlcov
```

## Adding New Tests

To add new tests:

1. Add test methods to existing test classes or create new classes
2. Follow the naming convention: `test_<what_is_being_tested>`
3. Use pytest assertions: `assert actual == expected`
4. Use `pytest.approx()` for floating-point comparisons
5. Run tests to verify: `python run_tests.py`

Example:
```python
def test_new_calculation(self):
    """Test description."""
    # Setup test data
    income_statement = {'revenue': 1000000}
    balance_sheet = {'total_assets': 500000}

    # Execute
    engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
    result = engine.calculate_something()

    # Assert
    assert result['value'] == pytest.approx(2.0, rel=0.01)
    assert result['rating'] == 'Expected Rating'
```

## Troubleshooting

### Import Errors
If you get import errors, ensure you're running from the correct directory:
```bash
cd "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp"
python tests/run_tests.py
```

### Module Not Found
The test file automatically adds the parent directory to sys.path. If you still have issues:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
```

### Coverage Not Working
Install pytest-cov:
```bash
pip install pytest-cov
```

## Test Results Interpretation

- **PASSED**: Test executed successfully
- **FAILED**: Test assertion failed (code bug)
- **ERROR**: Test execution failed (setup/cleanup issue)
- **SKIPPED**: Test was skipped (conditional skip)

## Contributing

When modifying financial formulas:
1. Add corresponding unit tests
2. Ensure all existing tests still pass
3. Update this README if adding new test classes
4. Aim for high code coverage (>80%)

## License

Same as the main project.
