# Banking Analysis Module

## Overview

The Banking Analysis Module provides comprehensive financial analysis specifically designed for Vietnamese banks. It calculates industry-specific metrics that are crucial for evaluating bank performance, risk management, and financial health.

## File Location

```
webapp/analysis/banking_analysis.py
```

## Key Metrics

### 1. Net Interest Margin (NIM) - Biên lãi thuần
**Formula:** `(Interest Income - Interest Expense) / Total Assets`

Measures the difference between interest income generated and interest paid to lenders, relative to total assets.

**Rating Scale:**
- > 3.5%: Excellent (Xuất sắc)
- 2.5-3.5%: Good (Tốt)
- < 2.5%: Weak (Yếu)

### 2. Non-Performing Loan Ratio (NPL) - Tỷ lệ nợ xấu
**Formula:** `Non-Performing Loans / Total Loans`

Indicates the percentage of loans that are in default or close to default. Uses loan loss reserve as a proxy if NPL data is not directly available.

**Rating Scale:**
- < 1%: Excellent (Xuất sắc)
- 1-2%: Good (Tốt)
- 2-3%: Acceptable (Chấp nhận được)
- > 3%: Risky (Rủi ro cao)

### 3. Loan Loss Reserve Ratio (LLR) - Tỷ lệ dự phòng rủi ro
**Formula:** `Loan Loss Reserve / Total Loans`

Shows the bank's provision for potential loan losses as a percentage of total loans. Higher ratios indicate more conservative risk management.

**Rating Scale:**
- ≥ 3%: Very Conservative (Thận trọng cao)
- 2-3%: Conservative (Thận trọng)
- 1-2%: Moderate (Trung bình)
- < 1%: Low (Dự phòng thấp)

### 4. Capital Adequacy Ratio (CAR) - Tỷ lệ an toàn vốn
**Formula:** `(Equity / Total Assets) * 10` (Simplified Basel approximation)

Measures a bank's capital in relation to its risk-weighted assets. This is a simplified approximation of the Basel III CAR ratio.

**Rating Scale:**
- > 12%: Strong (Mạnh)
- 8-12%: Adequate (Đủ)
- < 8%: Weak (Yếu)

### 5. Cost-to-Income Ratio - Tỷ lệ chi phí trên thu nhập
**Formula:** `Operating Expenses / Operating Income`

Indicates how efficiently a bank is operating. Lower ratios suggest better cost management.

**Rating Scale:**
- < 40%: Excellent (Xuất sắc)
- 40-50%: Good (Tốt)
- 50-60%: Average (Trung bình)
- > 60%: Weak (Yếu)

### 6. Loan-to-Deposit Ratio (LDR) - Tỷ lệ cho vay trên huy động
**Formula:** `Total Loans / Total Deposits`

Shows how much of a bank's deposits are being used for lending. Indicates liquidity management.

**Rating Scale:**
- 80-100%: Optimal (Tối ưu)
- < 80%: Under-lending (Cho vay thấp)
- > 100%: Over-leveraged (Vượt mức an toàn)

### 7. Credit Growth - Tăng trưởng tín dụng
**Formula:** `((Current Year Loans - Previous Year Loans) / Previous Year Loans) * 100`

Year-over-year growth rate of the loan portfolio.

**Rating Scale:**
- > 20%: Strong Growth (Tăng trưởng mạnh)
- 10-20%: Good Growth (Tăng trưởng tốt)
- 0-10%: Growth (Tăng trưởng)
- < 0%: Decline (Giảm)

### 8. Deposit Growth - Tăng trưởng tiền gửi
**Formula:** `((Current Year Deposits - Previous Year Deposits) / Previous Year Deposits) * 100`

Year-over-year growth rate of customer deposits.

**Rating Scale:**
- > 20%: Strong Growth (Tăng trưởng mạnh)
- 10-20%: Good Growth (Tăng trưởng tốt)
- 0-10%: Growth (Tăng trưởng)
- < 0%: Decline (Giảm)

## Bank Health Score

The module calculates a comprehensive **Bank Health Score** (0-100) based on four equally-weighted components:

### Component 1: Asset Quality (25%)
- **Metrics:** NPL Ratio, LLR
- **Focus:** Quality of loan portfolio and risk provisioning

### Component 2: Capital Strength (25%)
- **Metrics:** CAR, Equity/Assets
- **Focus:** Capital adequacy and solvency

### Component 3: Profitability (25%)
- **Metrics:** NIM, ROE, ROA
- **Focus:** Earnings generation efficiency

### Component 4: Efficiency (25%)
- **Metrics:** Cost-to-Income, LDR
- **Focus:** Operational efficiency and liquidity management

### Overall Rating Scale:
- **80-100:** Very Strong (Rất mạnh) - Green
- **65-79:** Strong (Mạnh) - Blue
- **50-64:** Average (Trung bình) - Yellow
- **35-49:** Weak (Yếu) - Orange
- **0-34:** Very Weak (Rất yếu) - Red

## Usage

### Basic Usage

```python
from webapp.analysis.banking_analysis import analyze_banking_sector

# Prepare your financial data
financial_ratios = {
    "net_interest_income": 25000,
    "roe": 18.5,
    "roa": 1.8,
}

balance_sheet = {
    "total_assets": 1500000,
    "equity_total": 150000,
    "loans_to_customers": 900000,
    "customer_deposits": 850000,
    "provision_credit_loss": 18000,
}

income_statement = {
    "interest_income": 50000,
    "financial_expense": 25000,
    "operating_expenses": 12000,
    "operating_profit": 28000,
}

previous_balance_sheet = {
    "loans_to_customers": 800000,
    "customer_deposits": 780000,
}

# Perform analysis
result = analyze_banking_sector(
    financial_ratios=financial_ratios,
    balance_sheet=balance_sheet,
    income_statement=income_statement,
    previous_balance_sheet=previous_balance_sheet
)

# Access results
print(f"NIM: {result['nim']['value']}%")
print(f"NPL Ratio: {result['npl_ratio']['value']}%")
print(f"Health Score: {result['health_score']['overall_score']}/100")
```

### Calculate Individual Metrics

```python
from webapp.analysis.banking_analysis import calculate_single_banking_metric

# Calculate just the NIM
nim_result = calculate_single_banking_metric(
    "nim",
    financial_ratios,
    balance_sheet,
    income_statement
)

print(f"NIM: {nim_result['value']}%")
print(f"Rating: {nim_result['rating']}")
```

### Calculate Specific Metrics Directly

```python
from webapp.analysis.banking_analysis import (
    calculate_nim,
    calculate_npl_ratio,
    calculate_car
)

# Calculate NIM
nim = calculate_nim(financial_ratios, balance_sheet, income_statement)

# Calculate NPL Ratio
npl = calculate_npl_ratio(balance_sheet)

# Calculate CAR
car = calculate_car(balance_sheet)
```

## Data Requirements

### Required Fields

**Financial Ratios:**
- `net_interest_income` (optional, can be calculated from income statement)
- `roe` - Return on Equity (%)
- `roa` - Return on Assets (%)

**Balance Sheet:**
- `total_assets` - Total assets
- `equity_total` - Total equity
- `loans_to_customers` - Total loans to customers (or `accounts_receivable` as proxy)
- `customer_deposits` - Customer deposits (or `liabilities_current` as proxy)
- `provision_credit_loss` - Loan loss reserve (for NPL and LLR calculations)

**Income Statement:**
- `interest_income` - Interest income
- `financial_expense` - Financial/interest expense
- `operating_expenses` - Operating expenses
- `operating_profit` - Operating profit (or can be calculated)

### Optional Fields

**Previous Year Balance Sheet** (for growth calculations):
- `loans_to_customers` - Previous year loans
- `customer_deposits` - Previous year deposits

## Error Handling

The module handles missing data gracefully:

- Uses proxy calculations when direct data is unavailable
- Returns default values (0.0) for missing fields
- Provides None values for growth calculations when previous year data is missing
- All calculations use safe division to avoid divide-by-zero errors

## Integration with Vietnamese Banking System

This module is specifically designed for Vietnamese banks and considers:

1. **Vietnamese Accounting Standards:** Compatible with Vietnamese financial reporting formats
2. **State Bank of Vietnam Regulations:** CAR approximation aligns with SBV requirements
3. **Local Market Conditions:** Rating thresholds tuned for Vietnamese banking sector
4. **Bilingual Support:** All labels and descriptions available in Vietnamese and English

## Common Vietnamese Banks

This module is suitable for analyzing major Vietnamese banks including:
- **VCB** - Vietcombank
- **TCB** - Techcombank
- **MBB** - MB Bank
- **STB** - Sacombank
- **CTG** - VietinBank
- **BID** - BIDV
- **ACB** - Asia Commercial Bank
- **VPB** - VPBank
- **HDB** - HDBank
- And other Vietnamese banks

## Testing

A test script is provided at:
```
webapp/analysis/test_banking_analysis.py
```

Run the test with:
```bash
python3 webapp/analysis/test_banking_analysis.py
```

## Module Structure

```
banking_analysis.py
├── Helper Functions
│   ├── _safe_divide()         - Safe division with defaults
│   ├── _safe_get()            - Safe dictionary access
│   ├── _calculate_yoy_growth() - YoY growth calculation
│   └── _rate_metric()         - Generic metric rating
│
├── Metric Calculation Functions
│   ├── calculate_nim()               - Net Interest Margin
│   ├── calculate_npl_ratio()         - NPL Ratio
│   ├── calculate_llr()               - Loan Loss Reserve
│   ├── calculate_car()               - Capital Adequacy Ratio
│   ├── calculate_cost_to_income()    - Cost-to-Income Ratio
│   ├── calculate_ldr()               - Loan-to-Deposit Ratio
│   ├── calculate_credit_growth()     - Credit Growth
│   └── calculate_deposit_growth()    - Deposit Growth
│
├── Health Score
│   └── calculate_bank_health_score() - Comprehensive scoring
│
└── Main Interface
    ├── analyze_banking_sector()      - Full analysis
    └── calculate_single_banking_metric() - Individual metric
```

## Version History

- **v1.0.0** - Initial release with all 8 banking metrics and health score

## Contributing

When extending this module:

1. Follow the existing naming conventions
2. Provide both Vietnamese and English labels
3. Include comprehensive documentation
4. Handle missing data gracefully
5. Add appropriate rating scales
6. Update the Bank Health Score if adding new components

## License

This module is part of the Vietnamese Financial Analysis Webapp project.
