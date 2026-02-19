# 📊 BÁO CÁO CHẤT LƯỢNG DỮ LIỆU (DATA QUALITY REPORT)

**Ngày tạo:** 2026-12-02  
**Database:** vietnam_stocks.db (996.5 MB)

---

## ✅ ĐÃ SỬA - FINANCIAL REPORTS (2026-12-02)

### 1. Financial Reports - Mapping HOẠT ĐỘNG TỐT
**Trạng thái:** ✅ ĐÃ FIX

| Table | Records | Symbols | % Valid Data |
|-------|---------|---------|--------------|
| balance_sheet | 88,961 | 1,701 | **100%** ✅ |
| income_statement | ~89,000 | 1,702 | **~100%** ✅ |
| financial_ratios | ~16,000 | 1,702 | **~100%** ✅ |
| cash_flow_statement | ~89,000 | 1,702 | **~100%** ✅ |

**Đã Fix:**
- Mapping function hoạt động đúng
- Chỉ 5 symbols (ngân hàng: MBB, STB, TCB, VCB + TCM) bị NULL do data cũ
- Đã re-update 284 records cho 5 symbols

**Ví dụ VCB (sau khi fix):**
- year: 2025, total_assets: 2,441,928,945,000,000, equity: 227,535,876,000,000

---

### 2. Company Info - ✅ ĐÃ FIX (2026-12-02)

| Table | Records | Symbols | Coverage |
|-------|---------|---------|----------|
| company_overview | 1,661 | 1,661 | 96.0% ✅ |
| shareholders | 32,596 | 1,709 | 98.8% ✅ |
| **officers** | **556** | **30** | **VN30** ✅ |
| **events** | **953** | **32** | **VN30+** ✅ |
| **news** | **300** | **30** | **VN30** ✅ |

**Đã Fix:**
- Fix bug column mismatch trong `events_news_updater.py` (news: 17 vs 18 columns)
- Update officers/events/news cho VN30 (30 symbols)
- **Lưu ý:** Cần chạy update cho tất cả 1,700+ symbols (tốn thời gian do rate limit)

---

## 🟡 VẤN ĐỀ TRUNG BÌNH (MEDIUM ISSUES)

### 3. Stocks Missing Industry Info
- **146 stocks** không có thông tin ngành (icb_name3 = NULL)
- Chiếm ~8.4% total listed stocks

### 4. Stocks Without Financial Data
- **29 stocks** listed nhưng không có balance_sheet
- Ví dụ: VSP, VLS, TS5, TEL, TAC, PYU, HHB, HAV...

---

## 🟢 DỮ LIỆU TỐT (GOOD DATA)

### Stocks Table
| Metric | Value |
|--------|-------|
| Total stocks | 1,730 |
| Listed | 1,730 (100%) |
| With organ_name | 1,730 (100%) |
| With exchange info | 1,579 (91.3%) |

### Exchange Distribution
| Exchange | Count |
|----------|-------|
| UPCOM | 876 |
| HSX/HOSE | 399 |
| HNX | 304 |
| DELISTED | 151 |

### Top Industries
| Industry | Count |
|----------|-------|
| Xây dựng và Vật liệu | 331 |
| Bất động sản | 130 |
| Vận tải | 108 |
| Sản xuất thực phẩm | 107 |
| Nước & Khí đốt | 93 |

---

## 📈 DATA COVERAGE BY YEAR

### Balance Sheet
| Year | Records | Symbols |
|------|---------|---------|
| 2025 | 4,649 | 1,152 |
| 2024 | 7,800 | 1,549 |
| 2023 | 7,822 | 1,582 |
| 2022 | 7,872 | 1,605 |

### Financial Ratios
| Year | Records | Symbols |
|------|---------|---------|
| 2025 | 29 | 10 |
| 2024 | 1,568 | 1,532 |
| 2023 | 1,596 | 1,563 |

---

## 🔧 KHUYẾN NGHỊ (RECOMMENDATIONS)

### Priority 1 - CRITICAL
1. **Fix mapping function** trong `financial_reports_updater.py`
   - Kiểm tra `_map_and_clean_data()` method
   - Đảm bảo DataFrame columns match với mapping dict
   
2. **Re-run financial data update** sau khi fix mapping
   - Xóa data hiện tại (hoặc backup)
   - Re-download toàn bộ financial reports

### Priority 2 - HIGH
3. **Fix officers/events/news updaters**
   - Kiểm tra tại sao chỉ có 5 symbols với officers
   - Kiểm tra news updater (0 records!)

### Priority 3 - MEDIUM
4. **Update missing industries** cho 146 stocks
5. **Review 29 stocks** không có financial data (có thể đã delisted)

---

## 📝 NEXT STEPS

```bash
# 1. Backup current database
cp vietnam_stocks.db vietnam_stocks_backup.db

# 2. Fix financial_reports_updater.py mapping

# 3. Re-run financial update (force)
python3 scripts/cli/update_financial_reports.py

# 4. Verify data quality
python3 scripts/doctor.py
```

---

## 🔍 FILES TO REVIEW

1. `stock_database/financial_reports_updater.py`
   - `_map_and_clean_data()` method
   - Column mappings: `BALANCE_SHEET_MAPPING`, `INCOME_STATEMENT_MAPPING`, etc.

2. `stock_database/company_info_updater.py`
   - `update_officers()` method
   - `update_events()` method  
   - `update_news()` method

3. `stock_database/data_updater_fixed.py`
