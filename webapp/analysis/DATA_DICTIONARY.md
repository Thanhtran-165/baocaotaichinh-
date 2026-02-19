# Data Dictionary - Vietnamese Financial Analysis Webapp

**Version:** 1.0.0
**Last Updated:** 2026-02-17
**Database:** SQLite
**Schema:** Financial Statements (Vietnamese Accounting Standards)

> **Note (source of truth):** Mapping/công thức được dùng trong code hiện lấy theo `webapp/analysis/data_contract.py` và `webapp/analysis/data_dictionary.yml`. File Markdown này là bản tóm tắt dễ đọc, có thể thiếu/khác tên cột nếu DB schema thay đổi.

## Table of Contents
1. [Balance Sheet (balance_sheet)](#balance-sheet)
2. [Income Statement (income_statement)](#income-statement)
3. [Cash Flow Statement (cash_flow_statement)](#cash-flow-statement)
4. [Financial Ratios (financial_ratios)](#financial-ratios)
5. [Unit Conventions](#unit-conventions)
6. [Column Aliases](#column-aliases)

---

## Balance Sheet

**Table Name:** `balance_sheet`
**Description:** Bảng cân đối kế toán - Statement of Financial Position

| DB Column Name | Code Variable Name | Data Type | Unit Convention | Definition/Formula | Notes |
|----------------|-------------------|-----------|-----------------|-------------------|-------|
| `total_assets` | `total_assets` | DECIMAL | VND | Total Assets = Current + Non-Current Assets | Tổng tài sản |
| `asset_current` | `current_assets` | DECIMAL | VND | Current Assets | Tài sản ngắn hạn |
| `asset_non_current` | `non_current_assets` | DECIMAL | VND | Non-Current Assets | Tài sản dài hạn |
| `cash_and_equivalents` | `cash` | DECIMAL | VND | Cash and Cash Equivalents | Tiền và tương đương tiền |
| `accounts_receivable` | `accounts_receivable` | DECIMAL | VND | Accounts Receivable | Phải thu khách hàng |
| `inventory` | `inventory` | DECIMAL | VND | Inventory | Hàng tồn kho |
| `liabilities_total` | `total_liabilities` | DECIMAL | VND | Total Liabilities | **Tổng nợ phải trả**. Primary key |
| `liabilities_current` | `current_liabilities` | DECIMAL | VND | Current Liabilities | **Nợ ngắn hạn**. Primary key |
| `liabilities_non_current` | `long_term_liabilities` | DECIMAL | VND | Non-Current Liabilities | Nợ dài hạn |
| `equity_total` | `total_equity` | DECIMAL | VND | Total Equity = Share Capital + Retained Earnings | **Vốn chủ sở hữu**. Primary key |
| `share_capital` | `share_capital` | DECIMAL | VND | Share Capital (Common Stock) | Vốn góp cổ đông |
| `retained_earnings` | `retained_earnings` | DECIMAL | VND | Retained Earnings | Lợi nhuận sau thuế chưa phân phối. Alias: `retained_profit` |

### Balance Sheet Column Aliases (Important!)

The following mappings are critical for data access:

- **`liabilities_total`** ← DB column `liabilities_total` (coded as `total_liabilities`)
- **`liabilities_current`** ← DB column `liabilities_current` (coded as `current_liabilities`)
- **`equity_total`** ← DB column `equity_total` (coded as `total_equity`)
- **`asset_current`** ← DB column `asset_current` (coded as `current_assets`)

---

## Income Statement

**Table Name:** `income_statement`
**Description:** Báo cáo kết quả kinh doanh - Statement of Profit or Loss

| DB Column Name | Code Variable Name | Data Type | Unit Convention | Definition/Formula | Notes |
|----------------|-------------------|-----------|-----------------|-------------------|-------|
| `revenue` | `revenue` | DECIMAL | VND | Total Revenue/Net Sales | Doanh thu thuần |
| `cost_of_goods_sold` | `cost_of_goods_sold` | DECIMAL | VND | Cost of Goods Sold (COGS) | Giá vốn hàng bán |
| `gross_profit` | `gross_profit` | DECIMAL | VND | Gross Profit = Revenue - COGS | Lợi nhuận gộp |
| `operating_profit` | `operating_profit` | DECIMAL | VND | Operating Profit (EBIT) | Lợi nhuận thuần từ HĐKD |
| `profit_before_tax` | `profit_before_tax` | DECIMAL | VND | Profit Before Tax (EBT) | **Lợi nhuận trước thuế**. Used for EBIT calculation |
| `corporate_income_tax` | `corporate_income_tax` | DECIMAL | VND | Corporate Income Tax Expense | Chi phí thuế TNDN |
| `net_profit` | `net_income` | DECIMAL | VND | Net Profit After Tax | Lợi nhuận sau thuế. Alias: `profit_after_tax` |
| `net_income` | `net_income` | DECIMAL | VND | Net Income (same as net_profit) | Lợi nhuận ròng |
| `operating_expenses` | `operating_expenses` | DECIMAL | VND | Total Operating Expenses | Chi phí hoạt động |
| `selling_expense` | `selling_expense` | DECIMAL | VND | Selling Expenses | Chi phí bán hàng |
| `admin_expense` | `administrative_expense` | DECIMAL | VND | Administrative Expenses | Chi phí quản lý doanh nghiệp |
| `financial_expense` | `interest_expense` | DECIMAL | VND | Financial Expenses (mainly interest) | Chi phí tài chính |
| `interest_expense` | `interest_expense` | DECIMAL | VND | Interest Expense | Chi phí lãi vay |
| `other_income` | `other_income` | DECIMAL | VND | Other Income | Thu nhập khác |
| `other_expenses` | `other_expenses` | DECIMAL | VND | Other Expenses | Chi phí khác |

### Income Statement Notes

- **`operating_profit`** or **`profit_before_tax`** can be used for EBIT (Earnings Before Interest and Taxes) calculations
- **`net_profit`** and **`net_income`** are the same field (use `net_income` in code for consistency)
- **`tax_expense`** is typically stored as `corporate_income_tax`

---

## Cash Flow Statement

**Table Name:** `cash_flow_statement`
**Description:** Báo cáo dòng tiền - Statement of Cash Flows

| DB Column Name | Code Variable Name | Data Type | Unit Convention | Definition/Formula | Notes |
|----------------|-------------------|-----------|-----------------|-------------------|-------|
| `net_cash_from_operating_activities` | `operating_cash_flow` | DECIMAL | VND | Cash Flow from Operations | **Dòng tiền từ hoạt động kinh doanh**. Positive = inflow |
| `purchase_purchase_fixed_assets` | `capital_expenditure` | DECIMAL | VND | Purchase of PPE (CapEx) | **Mua sắm TSCĐ**. **Typically NEGATIVE in DB** (cash outflow). Alias: `capex` |
| `net_cash_from_investing_activities` | `investing_cash_flow` | DECIMAL | VND | Cash Flow from Investing | Dòng tiền từ hoạt động đầu tư |
| `net_cash_from_financing_activities` | `financing_cash_flow` | DECIMAL | VND | Cash Flow from Financing | Dòng tiền từ hoạt động tài chính |
| `net_cash_flow_period` | `net_change_in_cash` | DECIMAL | VND | Net Change in Cash | Tăng giảm tiền trong kỳ |
| `cash_and_cash_equivalents_beginning` | `cash_beginning` | DECIMAL | VND | Cash at Beginning | Tiền đầu kỳ |
| `cash_and_cash_equivalents_ending` | `cash_ending` | DECIMAL | VND | Cash at End | Tiền cuối kỳ |
| `interest_expense_paid` | `interest_paid` | DECIMAL | VND | Interest Paid (Cash) | Tiền lãi đã trả |
| `corporate_income_tax_paid` | `tax_paid` | DECIMAL | VND | Tax Paid (Cash) | Tiền thuế đã trả |
| `dividends_paid` | `dividends_paid` | DECIMAL | VND | Dividends Paid | Cổ tức đã trả |

### Cash Flow Important Notes

- **`net_cash_from_operating_activities`** → coded as `operating_cash_flow`
- **`purchase_purchase_fixed_assets`** → coded as `capital_expenditure`
  - **CRITICAL:** This value is typically **NEGATIVE** in the database (cash outflow)
  - When calculating Free Cash Flow: `FCF = operating_cash_flow - ABS(capital_expenditure)`
  - Always use `abs()` when subtracting CapEx to ensure proper calculation

---

## Financial Ratios

**Table Name:** `financial_ratios`
**Description:** Các chỉ số tài chính - Financial Ratios

| DB Column Name | Code Variable Name | Data Type | Unit Convention | Definition/Formula | Notes |
|----------------|-------------------|-----------|-----------------|-------------------|-------|
| `current_ratio` | `current_ratio` | DECIMAL | x | Current Assets / Current Liabilities | Tỷ lệ thanh toán hiện hành |
| `quick_ratio` | `quick_ratio` | DECIMAL | x | (Current Assets - Inventory) / Current Liabilities | Tỷ lệ thanh toán nhanh |
| `cash_ratio` | `cash_ratio` | DECIMAL | x | Cash / Current Liabilities | Tỷ lệ tiền mặt |
| `debt_to_equity` | `debt_to_equity` | DECIMAL | x | Total Liabilities / Total Equity | Đòn bẩy tài chính |
| `debt_to_assets` | `debt_to_assets` | DECIMAL | decimal | Total Liabilities / Total Assets | Tỷ lệ nợ trên tài sản |
| `interest_coverage_ratio` | `interest_coverage` | DECIMAL | x | EBIT / Interest Expense | Khả năng thanh toán lãi vay |
| `gross_profit_margin` | `gross_margin` | DECIMAL | decimal | Gross Profit / Revenue | **Biên lợi nhuận gộp** (0.21 = 21%) |
| `net_profit_margin` | `net_profit_margin` | DECIMAL | decimal | Net Income / Revenue | **Biên lợi nhuận ròng** (0.15 = 15%) |
| `operating_margin` | `operating_margin` | DECIMAL | decimal | Operating Profit / Revenue | Biên lợi nhuận thuần |
| `ebitda_margin` | `ebitda_margin` | DECIMAL | decimal | EBITDA / Revenue | Biên lợi nhuận EBITDA |
| `roe` | `roe` | DECIMAL | decimal | Net Income / Equity | **ROE** (0.20 = 20%) |
| `roa` | `roa` | DECIMAL | decimal | Net Income / Total Assets | **ROA** (0.10 = 10%) |
| `roic` | `roic` | DECIMAL | decimal | NOPAT / Invested Capital | ROIC |
| `asset_turnover` | `asset_turnover` | DECIMAL | x | Revenue / Total Assets | Vòng quay tổng tài sản |
| `inventory_turnover` | `inventory_turnover` | DECIMAL | x | COGS / Average Inventory | Vòng quay tồn kho |
| `receivable_turnover` | `receivable_turnover` | DECIMAL | x | Revenue / Average Receivables | Vòng quay khoản phải thu |
| `days_sales_outstanding` | `dso` | DECIMAL | days | 365 / Receivable Turnover | Số days thu tiền |
| `days_inventory_outstanding` | `dio` | DECIMAL | days | 365 / Inventory Turnover | Số ngày tồn kho |
| `days_payable_outstanding` | `dpo` | DECIMAL | days | 365 / Payable Turnover | Số ngày trả tiền |
| `price_to_earnings` | `pe_ratio` | DECIMAL | x | Market Price / EPS | **P/E Ratio** |
| `price_to_book` | `pb_ratio` | DECIMAL | x | Market Price / Book Value per Share | **P/B Ratio** |
| `price_to_sales` | `ps_ratio` | DECIMAL | x | Market Cap / Revenue | **P/S Ratio** |
| `ev_to_ebitda` | `ev_ebitda` | DECIMAL | x | Enterprise Value / EBITDA | **EV/EBITDA** |

### Financial Ratios Critical Notes

- **All ratio/margin columns are stored as DECIMAL (0.21 = 21%)**
  - Example: `roe` = 0.20 means 20%
  - Example: `net_profit_margin` = 0.15 means 15%
  - Example: `gross_profit_margin` = 0.40 means 40%
- **Multiples (x) use unit "x"**: P/E, P/B, Current Ratio, etc. are stored as actual multiples (not percentages)
  - Example: `current_ratio` = 1.5 means 1.5x
  - Example: `pe_ratio` = 10 means 10x
- **Days metrics use unit "days"**: DSO, DIO, DPO are stored as actual days
  - Example: `dso` = 45 means 45 days

---

## Unit Conventions

### Value Units

| Unit Type | Convention | Examples | Usage |
|-----------|------------|----------|-------|
| **VND** | Raw amounts in Vietnamese Dong | 1,000,000,000 | Balance sheet items, income statement items, cash flows |
| **decimal** | Decimal representation (0.21 = 21%) | 0.20, 0.15 | Profit margins, ROE, ROA, debt ratios |
| **x** | Multiple/turnover ratio | 1.5, 2.0, 10.0 | P/E, P/B, current ratio, asset turnover |
| **days** | Number of days | 45, 60, 90 | DSO, DIO, DPO |

### Display Conversions (for UI)

- **Billions (tỷ):** Divide raw VND by 1,000,000,000
  - Example: 1,000,000,000,000 VND → 1,000 tỷ
- **Millions (triệu):** Divide raw VND by 1,000,000
  - Example: 15,000,000,000 VND → 15,000 triệu
- **Percentages:** Multiply decimal by 100
  - Example: 0.20 → 20%
  - Example: 0.15 → 15%

---

## Column Aliases

### Primary Aliases (Used in Code)

These are the **preferred** variable names to use in Python code:

| Preferred Code Name | DB Column Name | Table |
|---------------------|----------------|-------|
| `total_assets` | `total_assets` | balance_sheet |
| `current_assets` | `assets_current` | balance_sheet |
| `total_liabilities` | `liabilities_total` | balance_sheet |
| `current_liabilities` | `liabilities_current` | balance_sheet |
| `total_equity` | `equity_total` | balance_sheet |
| `long_term_debt` | `long_term_debt` | balance_sheet |
| `short_term_debt` | `short_term_debt` | balance_sheet |
| `retained_earnings` | `retained_earnings` | balance_sheet |
| `revenue` | `revenue` | income_statement |
| `net_income` | `net_profit` or `net_income` | income_statement |
| `gross_profit` | `gross_profit` | income_statement |
| `operating_profit` | `operating_profit` | income_statement |
| `profit_before_tax` | `profit_before_tax` | income_statement |
| `operating_cash_flow` | `net_cash_from_operating_activities` | cash_flow_statement |
| `capital_expenditure` | `purchase_purchase_fixed_assets` | cash_flow_statement |
| `investing_cash_flow` | `net_cash_from_investing_activities` | cash_flow_statement |
| `financing_cash_flow` | `net_cash_from_financing_activities` | cash_flow_statement |

### Fallback Aliases (Supported)

The code supports these fallback names via the `_get_value()` function:

| Code Name | DB Name | Fallback DB Names |
|-----------|---------|-------------------|
| `total_liabilities` | `liabilities_total` | - |
| `current_liabilities` | `liabilities_current` | - |
| `total_equity` | `equity_total` | - |
| `current_assets` | `assets_current` | - |
| `long_term_debt` | `long_term_debt` | `debt_non_current`, `non_current_debt` |
| `short_term_debt` | `short_term_debt` | `debt_current`, `current_debt` |
| `accounts_payable` | `accounts_payable` | `payables` |
| `retained_earnings` | `retained_earnings` | `retained_profit` |
| `operating_income` | `operating_profit` | `operating_income` |
| `cost_of_goods_sold` | `cost_of_goods_sold` | `cogs`, `cost_of_revenue` |
| `selling_expense` | `selling_expense` | `selling_expenses`, `sales_marketing_expense` |
| `admin_expense` | `admin_expense` | `administrative_expense`, `general_admin_expense` |

---

## Common Calculations

### Free Cash Flow (FCF)
```python
operating_cash_flow = cash_flow.get('net_cash_from_operating_activities', 0)
capex = cash_flow.get('purchase_purchase_fixed_assets', 0)  # Typically negative
fcf = operating_cash_flow - abs(capex)  # Always subtract absolute value
```

### EBIT (Earnings Before Interest and Taxes)
```python
# Option 1: Use operating_profit (preferred)
ebit = income_statement.get('operating_profit', 0)

# Option 2: Calculate from profit_before_tax
profit_before_tax = income_statement.get('profit_before_tax', 0)
interest_expense = income_statement.get('interest_expense', 0)
ebit = profit_before_tax + interest_expense
```

### Working Capital
```python
current_assets = balance_sheet.get('assets_current', 0)
current_liabilities = balance_sheet.get('liabilities_current', 0)
working_capital = current_assets - current_liabilities
```

### Debt-to-Equity
```python
total_liabilities = balance_sheet.get('liabilities_total', 0)
total_equity = balance_sheet.get('equity_total', 0)
debt_to_equity = total_liabilities / total_equity if total_equity > 0 else 0
```

---

## Data Quality Notes

### Null Values
- All financial columns can be NULL (missing data)
- Always use `get()` with default values or `_safe_get()` function
- Example: `total_assets = balance_sheet.get('total_assets', 0)`

### Zero Values
- Zero values (0) are distinct from NULL
- Zero means the item exists but has no value
- NULL means the item is not reported

### Negative Values
- **Capital Expenditure (`purchase_purchase_fixed_assets`)**: Typically negative (cash outflow)
- **Net Loss**: When `net_income` is negative
- **Negative Cash Flow**: When `operating_cash_flow` is negative

### Quarter vs Year
- **Yearly data (FY):** `quarter IS NULL`
- **Quarterly data (Q1–Q4):** `quarter BETWEEN 1 AND 4`
- `quarter = 5` may appear in `financial_ratios` as legacy placeholders, but in the current DB it is **incomplete (mostly/all NULL fields)** and should be ignored.
- Always check `quarter` (and prefer explicit `period_type`/`as_of_period` metadata in API responses) to avoid period-mismatch.

### Important: `financial_ratios` period semantics (do not mix silently)
- `eps_vnd` in quarterly rows behaves like **quarter EPS** (Q1+Q2+Q3+Q4 ≈ annual EPS).
- `price_to_earnings` (P/E) in quarterly rows is a **snapshot multiple** computed by the data source and may use **TTM/FY EPS**, not the quarter `eps_vnd`.
  - Do **not** validate/filter quarterly P/E using quarterly `eps_vnd` unless you compute a proper TTM EPS proxy.

---

## Database Schema Metadata

### Common Columns (All Tables)
- `symbol` TEXT: Stock ticker (e.g., 'VCB', 'VIC')
- `year` INTEGER: Financial year (e.g., 2024)
- `quarter` INTEGER: Quarter (1-4) or NULL/5 for yearly
- `period` TEXT: Period label (e.g., '2024', '2024Q1')
- `source` TEXT: Data source (e.g., 'fiin', 'ssi')
- `updated_at` TEXT: Last update timestamp
- `created_at` TEXT: Creation timestamp

### Primary Keys
- Composite: `(symbol, year, quarter, source)`
- Multiple entries can exist for same symbol/year/quarter from different sources

---

## Best Practices

### 1. Always Handle NULLs
```python
# Good
revenue = income_statement.get('revenue', 0) or 0

# Bad
revenue = income_statement['revenue']  # May raise KeyError
```

### 2. Use Absolute Value for CapEx
```python
# Good
capex = abs(cash_flow.get('purchase_purchase_fixed_assets', 0))
fcf = operating_cash_flow - capex

# Bad - will give wrong result if capex is negative
fcf = operating_cash_flow - capital_expenditure
```

### 3. Check Division by Zero
```python
# Good
if total_equity and total_equity > 0:
    debt_to_equity = total_liabilities / total_equity
else:
    debt_to_equity = None

# Bad - may raise ZeroDivisionError
debt_to_equity = total_liabilities / total_equity
```

### 4. Use Column Aliases
```python
# Good - uses data_contract which handles aliases
from data_contract import get_value
total_liabilities = get_value(balance_sheet, 'total_liabilities')

# Also good - direct use of DB column
total_liabilities = balance_sheet.get('liabilities_total', 0)

# Bad - inconsistent naming
liab = balance_sheet.get('liabilities_total', 0)
```

### 5. Understand Unit Conventions
```python
# Good - ratio is already decimal (0.20 = 20%)
roe = ratios.get('roe', 0)
if roe > 0.15:  # 15% threshold
    rating = "Good"

# Bad - incorrectly treating as percentage
if roe > 15:  # This will never match!
    rating = "Good"
```

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-15 | Initial version - comprehensive documentation of all DB columns and mappings |

---

## Maintainer Notes

This document is the **single source of truth** for:
- Database column names
- Python code variable names
- Unit conventions
- Data type definitions
- Column aliases

**When adding new columns:**
1. Update this document first
2. Add column to `data_contract.py`
3. Update analysis modules to use new columns
4. Add tests for new columns

**When modifying existing columns:**
1. Check all usages via `grep -r "column_name"`
2. Update this document
3. Update `data_contract.py` if aliases change
4. Update all dependent code
