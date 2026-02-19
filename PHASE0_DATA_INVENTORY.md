# Phase 0: Data Inventory Report

**Ngày tạo:** 2026-02-14
**Mục đích:** Đối chiếu kế hoạch UI với thực trạng dữ liệu

---

## 1. Tổng quan Database

| Bảng | Số records | Ghi chú |
|------|-----------|---------|
| `stocks` | 1,730 | Danh sách cổ phiếu |
| `stock_industry` | 1,584 | Thông tin ngành ICB |
| `balance_sheet` | 88,961 | Bảng cân đối kế toán |
| `income_statement` | 88,945 | Báo cáo kết quả KD |
| `cash_flow_statement` | 89,133 | Báo cáo lưu chuyển tiền |
| `financial_ratios` | 18,708 | Các chỉ số tài chính |

**Database file:** `vietnam_stocks.db` (~1GB)

---

## 2. Phân bố theo Ngành (ICB3)

| Ngành | Số công ty |
|-------|-----------|
| Xây dựng và Vật liệu | 331 |
| Bất động sản | 130 |
| Vận tải | 108 |
| Sản xuất thực phẩm | 107 |
| Nước & Khí đốt | 93 |
| Hóa chất | 73 |
| Hàng cá nhân | 61 |
| Tư vấn & Hỗ trợ KD | 56 |
| Sản xuất & Phân phối Điện | 52 |
| Dược phẩm | 50 |
| Du lịch & Giải trí | 48 |
| Dịch vụ tài chính | 47 |
| Kim loại | 46 |
| Bia và đồ uống | 43 |
| Khai khoáng | 40 |
| **Ngân hàng** | 27 |
| Điện tử & Thiết bị điện | 24 |

---

## 3. Độ phủ dữ liệu (Data Completeness)

### 3.1 Financial Ratios (18,708 records)

| Chỉ số | Có data | % Coverage |
|--------|---------|------------|
| `roe` | 83 | 0.4% |
| `roa` | 83 | 0.4% |
| `financial_leverage` | 83 | 0.4% |
| `price_to_book` | 80 | 0.4% |
| `price_to_earnings` | 80 | 0.4% |
| `ev_to_ebitda` | 25 | 0.1% |
| `ev_to_ebit` | 25 | 0.1% |
| `gross_margin` | 25 | 0.1% |
| `ebit_margin` | 25 | 0.1% |
| `net_profit_margin` | 25 | 0.1% |
| `inventory_turnover` | 25 | 0.1% |
| `current_ratio` | 25 | 0.1% |
| `quick_ratio` | 25 | 0.1% |
| `cash_ratio` | 25 | 0.1% |
| `beta` | 0 | 0% |

### 3.2 Balance Sheet (88,961 records)

| Trường | Có data | % Coverage |
|--------|---------|------------|
| `total_assets` | 88,961 | 100% |
| `accounts_receivable` | 86,998 | 98% |
| `inventory` | 80,989 | 91% |
| `cash_and_equivalents` | ~88,000 | ~99% |
| `liabilities_total` | ~88,000 | ~99% |
| `equity_total` | ~88,000 | ~99% |

### 3.3 Cash Flow Statement (89,133 records)

| Trường | Có data | % Coverage |
|--------|---------|------------|
| `net_cash_from_operating_activities` | 89,067 | ~100% |
| `net_cash_from_investing_activities` | 89,058 | ~100% |
| `net_cash_from_financing_activities` | 88,857 | ~99% |
| `purchase_purchase_fixed_assets` (CAPEX) | 88,424 | ~99% |
| `depreciation_fixed_assets` | 80,338 | ~90% |
| `dividends_paid` | 80,026 | ~90% |

---

## 4. Đặc thù theo Loại hình Doanh nghiệp

### 4.1 Ngân hàng (VD: VCB)

**Balance Sheet:** Có data đầy đủ
- total_assets, cash, liabilities, equity

**Income Statement:** CHỈ có `net_profit`
- ❌ KHÔNG có: revenue, gross_profit, operating_profit
- → Đặc thù ngân hàng: nguồn thu từ lãi, không phải bán hàng

**Financial Ratios:** Có P/B, P/E, ROE, ROA, NPM
- ❌ KHÔNG có: D/E, Gross Margin, Current Ratio, Inventory Turnover
- → Ngân hàng không có hàng tồn kho, D/E không áp dụng

### 4.2 Sản xuất (VD: HPG)

**Balance Sheet:** Có data đầy đủ
- total_assets, inventory, accounts_receivable, liabilities, equity

**Income Statement:** Có data đầy đủ
- net_revenue, cost_of_goods_sold, gross_profit, operating_profit, net_profit

**Financial Ratios:** Có đầy đủ
- P/E, P/B, ROE, Gross Margin, D/E, Current Ratio, Inventory Turnover

---

## 5. Phát hiện Issues

### Issue 1: Period format lạ
- Có `2021-Q5`, `2022-Q5`... thay vì yearly
- **Giả định:** Q5 = Yearly (cả năm)

### Issue 2: Financial Ratios coverage thấp
- Chỉ ~83 records có ROE/ROA/PB/PE
- Nhưng ~88,000 records trong balance_sheet/income_statement
- **Nguyên nhân:** Ratios được tính riêng, có thể thiếu nguồn data

### Issue 3: Beta = 0
- Không có data beta trong database
- **Impact:** Không hiển thị được risk metrics

### Issue 4: Ngân hàng thiếu income line items
- Chỉ có net_profit, không có revenue breakdown
- **Impact:** UI cần ẩn các trường không áp dụng cho ngân hàng

---

## 6. Mapping: Taxonomy vs Database

### 6.1 Balance Sheet - KHỚP 100%

| Taxonomy field | DB column | Status |
|---------------|-----------|--------|
| `total_assets` | `total_assets` | OK |
| `asset_current` | `asset_current` | OK |
| `cash_and_equivalents` | `cash_and_equivalents` | OK |
| `inventory` | `inventory` | OK |
| `accounts_receivable` | `accounts_receivable` | OK |
| `liabilities_total` | `liabilities_total` | OK |
| `equity_total` | `equity_total` | OK |

### 6.2 Income Statement - KHỚP 100%

| Taxonomy field | DB column | Status |
|---------------|-----------|--------|
| `net_revenue` | `net_revenue` | OK |
| `cost_of_goods_sold` | `cost_of_goods_sold` | OK |
| `gross_profit` | `gross_profit` | OK |
| `operating_profit` | `operating_profit` | OK |
| `net_profit` | `net_profit` | OK |
| `eps` | `eps` | OK |

### 6.3 Cash Flow - KHỚP 100%

| Taxonomy field | DB column | Status |
|---------------|-----------|--------|
| `net_cash_from_operating_activities` | `net_cash_from_operating_activities` | OK |
| `net_cash_from_investing_activities` | `net_cash_from_investing_activities` | OK |
| `net_cash_from_financing_activities` | `net_cash_from_financing_activities` | OK |
| `depreciation_fixed_assets` | `depreciation_fixed_assets` | OK |
| `dividends_paid` | `dividends_paid` | OK |

### 6.4 Financial Ratios - KHỚP 100% (columns)

| Taxonomy field | DB column | Status |
|---------------|-----------|--------|
| `roe` | `roe` | OK |
| `roa` | `roa` | OK |
| `price_to_book` | `price_to_book` | OK |
| `price_to_earnings` | `price_to_earnings` | OK |
| `debt_to_equity` | `debt_to_equity` | OK |
| `gross_margin` | `gross_margin` | OK |
| `current_ratio` | `current_ratio` | OK |
| `inventory_turnover` | `inventory_turnover` | OK |
| `beta` | `beta` | Column exists, but NO DATA |

---

## 7. Kết luận & Khuyến nghị

### 7.1 Có thể implement ngay (UI)

**Balance Sheet - Tất cả ngành:**
- total_assets, asset_current/non_current
- cash_and_equivalents, accounts_receivable, inventory
- liabilities_total, current/non_current
- equity_total, retained_earnings

**Income Statement - Phi ngân hàng:**
- net_revenue, cost_of_goods_sold, gross_profit
- operating_profit, net_profit, eps

**Income Statement - Ngân hàng:**
- CHỈ hiển thị: net_profit, eps
- ẨN: revenue, gross_profit, operating_profit

**Cash Flow - Tất cả ngành:**
- net_cash_from_operating_activities
- net_cash_from_investing_activities
- net_cash_from_financing_activities
- net_cash_flow_period

**Financial Ratios:**
- Hiển thị theo industry_profile() trong taxonomy
- Ẩn nếu data = NULL

### 7.2 Cần lưu ý khi implement UI

1. **Kiểm tra NULL** trước khi hiển thị bất kỳ field nào
2. **Ẩn section** nếu tất cả fields đều NULL
3. **Hiển thị badge loại hình DN** (Ngân hàng, BĐS, Sản xuất...)
4. **Industry-specific metrics** theo taxonomy đã có sẵn

### 7.3 Gap cần bổ sung (nếu muốn)

| Field | Mức độ ưu tiên | Ghi chú |
|-------|---------------|---------|
| `beta` | Trung bình | Cần tính từ price history |
| `nim` (Ngân hàng) | Cao | Net Interest Margin |
| `npl_ratio` (Ngân hàng) | Cao | Non-performing Loan ratio |
| `car` (Ngân hàng) | Trung bình | Capital Adequacy Ratio |

---

## 8. Approval for Phase 1

**Status:** READY TO PROCEED

**Điều kiện:**
- [x] Schema khớp với taxonomy
- [x] Data có sẵn cho balance_sheet, income_statement, cash_flow
- [x] Industry classification có sẵn
- [ ] Financial ratios coverage thấp nhưng có thể dùng

**Next Step:** Bắt đầu Phase 1 - Thiết kế UI

---
*Report generated automatically by Claude Code*
