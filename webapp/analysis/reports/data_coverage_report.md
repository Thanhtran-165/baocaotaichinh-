# Data Coverage Report

**Generated:** 2026-02-15 23:07:13

---

## Executive Summary

This report provides a comprehensive overview of data coverage across the Vietnamese financial database. It includes null rate analysis, year coverage, and industry distributions.

## Table Coverage Analysis

### balance_sheet

- **Total Rows:** 78,607
- **Years Covered:** 2005-2025
- **Columns Analyzed:** 25

**⚠️ High Null Rate Columns (>50%):**

- `quarter`: 100.0% null

**✅ Good Coverage Columns (≤10% null):**

- `symbol`: 0.0% null
- `period`: 0.0% null
- `year`: 0.0% null
- `cash_and_equivalents`: 0.0% null
- `total_assets`: 0.0% null
- `liabilities_total`: 0.0% null
- `equity_total`: 0.0% null
- `total_equity_and_liabilities`: 0.0% null
- `source`: 0.0% null
- `fixed_assets`: 0.02% null
- `retained_earnings`: 0.03% null
- `share_capital`: 0.06% null
- `non_current_assets_other`: 0.2% null
- `asset_current`: 2.5% null
- `accounts_receivable`: 2.5% null
- `current_assets_other`: 2.5% null
- `asset_non_current`: 2.5% null
- `liabilities_current`: 2.5% null
- `liabilities_non_current`: 5.58% null
- `inventory`: 5.7% null
- `equity_other`: 7.24% null

### cash_flow_statement

- **Total Rows:** 78,727
- **Years Covered:** 2005-2025
- **Columns Analyzed:** 40

**⚠️ High Null Rate Columns (>50%):**

- `quarter`: 100.0% null
- `lease_principal_payments`: 99.91% null
- `interest_and_dividend_income`: 99.87% null
- `payment_for_capital_contribution_buyback_shares`: 69.43% null

**✅ Good Coverage Columns (≤10% null):**

- `symbol`: 0.0% null
- `period`: 0.0% null
- `year`: 0.0% null
- `source`: 0.0% null
- `net_cash_from_operating_activities`: 0.07% null
- `net_cash_flow_period`: 0.07% null
- `cash_and_cash_equivalents_beginning`: 0.07% null
- `cash_and_cash_equivalents_ending`: 0.07% null
- `net_cash_from_investing_activities`: 0.08% null
- `dividends_and_profits_received`: 0.2% null
- `net_cash_from_financing_activities`: 0.27% null
- `purchase_purchase_fixed_assets`: 0.73% null
- `proceeds_from_disposal_fixed_assets`: 4.18% null
- `repayments_of_borrowings`: 5.49% null
- `proceeds_from_borrowings`: 6.19% null
- `depreciation_fixed_assets`: 9.84% null
- `loans_other_collections`: 9.94% null

### financial_ratios

- **Total Rows:** 73,254
- **Years Covered:** 2005-2025
- **Columns Analyzed:** 41

**⚠️ High Null Rate Columns (>50%):**

- `beta`: 100.0% null
- `ev_to_ebit`: 100.0% null

**✅ Good Coverage Columns (≤10% null):**

- `symbol`: 0.0% null
- `period`: 0.0% null
- `year`: 0.0% null
- `source`: 0.0% null
- `equity_to_charter_capital`: 0.04% null
- `financial_leverage`: 0.04% null
- `net_profit_margin`: 0.05% null
- `fixed_assets_to_equity`: 0.07% null
- `shares_outstanding_millions`: 0.18% null
- `eps_vnd`: 0.18% null
- `market_cap_billions`: 0.2% null
- `price_to_earnings`: 0.2% null
- `price_to_cash_flow`: 0.2% null
- `roa`: 0.22% null
- `roe`: 0.43% null
- `price_to_sales`: 0.45% null
- `bvps_vnd`: 0.66% null
- `debt_to_equity`: 0.75% null
- `price_to_book`: 0.84% null
- `roic`: 2.12% null
- `ebit_billions`: 2.47% null
- `ebit_margin`: 2.48% null
- `ev_to_ebitda`: 2.63% null
- `ebitda_billions`: 2.65% null
- `current_ratio`: 2.65% null
- `quick_ratio`: 2.65% null
- `cash_ratio`: 2.65% null
- `asset_turnover`: 2.66% null
- `days_sales_outstanding`: 2.87% null
- `cash_conversion_cycle`: 2.87% null
- `days_payable_outstanding`: 3.0% null
- `fixed_asset_turnover`: 3.03% null
- `gross_margin`: 3.5% null
- `days_inventory_outstanding`: 5.89% null
- `inventory_turnover`: 5.89% null
- `debt_to_equity_adjusted`: 5.94% null
- `interest_coverage_ratio`: 6.1% null

### income_statement

- **Total Rows:** 78,674
- **Years Covered:** 2005-2025
- **Columns Analyzed:** 25

**⚠️ High Null Rate Columns (>50%):**

- `quarter`: 100.0% null
- `eps`: 100.0% null
- `net_financial_income`: 99.83% null
- `minority_interest`: 51.69% null

**✅ Good Coverage Columns (≤10% null):**

- `symbol`: 0.0% null
- `period`: 0.0% null
- `year`: 0.0% null
- `net_profit_parent_company`: 0.0% null
- `operating_expenses`: 0.0% null
- `profit_before_tax`: 0.0% null
- `net_profit`: 0.0% null
- `net_profit_parent_company_post`: 0.0% null
- `source`: 0.0% null
- `revenue`: 0.01% null
- `profit_growth`: 0.23% null
- `revenue_growth`: 0.24% null
- `corporate_income_tax`: 1.28% null
- `financial_income`: 2.57% null
- `operating_profit`: 2.57% null
- `net_revenue`: 2.58% null
- `gross_profit`: 2.58% null
- `other_income`: 2.58% null
- `financial_expense`: 3.37% null
- `cost_of_goods_sold`: 3.92% null

### stock_industry

- **Total Rows:** 1,584
- **Years Covered:** N/A
- **Columns Analyzed:** 12

**✅ Good Coverage Columns (≤10% null):**

- `ticker`: 0.0% null
- `icb_code`: 0.0% null
- `icb_name2`: 0.0% null
- `en_icb_name2`: 0.0% null
- `icb_name3`: 0.0% null
- `en_icb_name3`: 0.0% null
- `icb_name4`: 0.0% null
- `en_icb_name4`: 0.0% null
- `icb_code1`: 0.0% null
- `icb_code2`: 0.0% null
- `icb_code3`: 0.0% null
- `icb_code4`: 0.0% null

### stock_price_history

- **Total Rows:** 4,354,297
- **Years Covered:** N/A
- **Columns Analyzed:** 7

**✅ Good Coverage Columns (≤10% null):**

- `symbol`: 0.0% null
- `time`: 0.0% null
- `open`: 0.0% null
- `high`: 0.0% null
- `low`: 0.0% null
- `close`: 0.0% null
- `volume`: 0.0% null

## Stock Price History Details

**Total Symbols with Price Data:** 1,659

### Top 20 Symbols by Price Data Points

| Rank | Symbol | Data Points |
|------|--------|-------------|
| 1 | DHA | 5,332 |
| 2 | GIL | 5,332 |
| 3 | GMD | 5,332 |
| 4 | HAS | 5,327 |
| 5 | HAP | 5,326 |
| 6 | BBC | 5,325 |
| 7 | AGF | 5,321 |
| 8 | CID | 5,013 |
| 9 | BT6 | 5,012 |
| 10 | KDC | 5,000 |
| 11 | HTV | 4,981 |
| 12 | KHP | 4,959 |
| 13 | BBS | 4,947 |
| 14 | CII | 4,896 |
| 15 | BMP | 4,858 |
| 16 | COM | 4,832 |
| 17 | CYC | 4,832 |
| 18 | DAC | 4,801 |
| 19 | CTB | 4,797 |
| 20 | CLC | 4,767 |

### Bottom 10 Symbols by Price Data Points

| Rank | Symbol | Data Points |
|------|--------|-------------|
| 1650 | TCX | 45 |
| 1651 | HPO | 44 |
| 1652 | HHB | 41 |
| 1653 | RGG | 38 |
| 1654 | BQP | 34 |
| 1655 | EGL | 33 |
| 1656 | VPX | 8 |
| 1657 | VLS | 6 |
| 1658 | VCK | 5 |
| 1659 | EAD | 1 |

## Stock Industry Analysis

**Total Industries (ICB Level 3):** 36

### Industries by Stock Count

| Rank | Industry | Stock Count |
|------|----------|-------------|
| 1 | Xây dựng và Vật liệu | 331 |
| 2 | Bất động sản | 130 |
| 3 | Vận tải | 108 |
| 4 | Sản xuất thực phẩm | 107 |
| 5 | Nước & Khí đốt | 93 |
| 6 | Hóa chất | 73 |
| 7 | Hàng cá nhân | 61 |
| 8 | Tư vấn & Hỗ trợ Kinh doanh | 56 |
| 9 | Sản xuất & Phân phối Điện | 52 |
| 10 | Dược phẩm | 50 |
| 11 | Du lịch & Giải trí | 48 |
| 12 | Dịch vụ tài chính | 47 |
| 13 | Kim loại | 46 |
| 14 | Bia và đồ uống | 43 |
| 15 | Khai khoáng | 40 |
| 16 | Công nghiệp nặng | 35 |
| 17 | Truyền thông | 32 |
| 18 | Hàng công nghiệp | 29 |
| 19 | Ngân hàng | 27 |
| 20 | Điện tử & Thiết bị điện | 24 |
| 21 | Bán lẻ | 22 |
| 22 | Lâm nghiệp và Giấy | 20 |
| 23 | Ô tô và phụ tùng | 18 |
| 24 | Thiết bị và Phần cứng | 15 |
| 25 | Phần mềm & Dịch vụ Máy tính | 12 |
| 26 | Bảo hiểm phi nhân thọ | 12 |
| 27 | Thiết bị và Dịch vụ Y tế | 11 |
| 28 | Hàng gia dụng | 10 |
| 29 | Thiết bị, Dịch vụ và Phân phối Dầu khí | 9 |
| 30 | Viễn thông cố định | 5 |
| 31 | Thuốc lá | 4 |
| 32 | Phân phối thực phẩm & dược phẩm | 4 |
| 33 | Viễn thông di động | 3 |
| 34 | Sản xuất Dầu khí | 3 |
| 35 | Hàng hóa giải trí | 3 |
| 36 | Bảo hiểm nhân thọ | 1 |

## Key Findings

### Data Quality Concerns

- **income_statement**: 4/25 columns have >50% null rate
- **cash_flow_statement**: 4/40 columns have >50% null rate
- **financial_ratios**: 2/41 columns have >50% null rate
- **balance_sheet**: 1/25 columns have >50% null rate

### Year Coverage Summary

- **balance_sheet**: 2005-2025
- **cash_flow_statement**: 2005-2025
- **financial_ratios**: 2005-2025
- **income_statement**: 2005-2025

---

*Report generated by data_coverage_scan.py*
