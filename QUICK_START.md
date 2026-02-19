# ✅ Module Báo Cáo Tài Chính - SẴ SÀNG SỬ DỤNG!

## 🎉 Kết quả Test

Module đã hoạt động thành công:
- ✅ Balance Sheet: 12 records
- ✅ Income Statement: 12 records
- ✅ Cash Flow: 12 records
- ✅ Financial Ratios: 12 records

**Tổng: 48 records cho VCB đã được load thành công!**

## 🚀 Cách sử dụng ngay

### 1. Cập nhật cho một mã cổ phiếu

```python
from stock_database import StockDatabase
from stock_database.paths import default_db_path

with StockDatabase(str(default_db_path())) as db:
    # Cập nhật tất cả báo cáo cho VCB
    results = db.update_all_financial_reports('VCB', period='year')
    print(f"Đã load {sum(results.values())} records")
```

### 2. Cập nhật bằng CLI

```bash
# Quick update (yearly) cho 1 mã
python3 scripts/cli/update_financial_reports.py VCB
```

Hoặc interactive mode:

```bash
python3 scripts/cli/update_financial_reports.py
```

### 2b. Chạy Web UI

```bash
python3 scripts/cli/run_web.py --reload
```

Mở: `http://127.0.0.1:8008/`

### 3. Truy vấn dữ liệu

```python
from stock_database import StockDatabase
from stock_database.paths import default_db_path

with StockDatabase(str(default_db_path())) as db:
    # Lấy bảng cân đối kế toán
    balance_sheet = db.get_balance_sheet('VCB', year=2024)
    print(balance_sheet)

    # Lấy báo cáo kết quả kinh doanh
    income = db.get_income_statement('VCB', year=2024)
    print(income)

    # Lấy tất cả báo cáo
    all_reports = db.get_all_financial_reports('VCB')
    for report_type, df in all_reports.items():
        print(f"{report_type}: {len(df)} rows")
```

## 📊 Cấu trúc Data

### Balance Sheet (balance_sheet)
- Tài sản ngắn hạn, dài hạn
- Nợ phải trả
- Vốn chủ sở hữu
- ... (29 columns)

### Income Statement (income_statement)
- Doanh thu
- Lợi nhuận
- Chi phí
- ... (24 columns)

### Cash Flow (cash_flow_statement)
- Lưu chuyển tiền từ HĐKD
- Lưu chuyển tiền từ đầu tư
- Lưu chuyển tiền từ tài chính
- ... (42 columns)

### Financial Ratios (financial_ratios)
- ROE, ROA, P/E, P/B
- Các chỉ số thanh khoản
- Các chỉ số định giá
- ... (39 columns)

## ⚡ Tốc độ

- **Rate limit**: 60 requests/phút (đã tối ưu)
- **Tốc độ**: ~1 giây/request
- **1 symbol (4 báo cáo)**: ~4-5 giây
- **30 symbols (VN30)**: ~2-3 phút

## 🔧 Các Script có sẵn

1. **scripts/cli/update_financial_reports.py** - Cập nhật data với CLI
2. **scripts/cli/migrate_financial_reports.py** - Tạo bảng trong DB
3. **scripts/dev/test_rate_limiting_mock.py** - Test rate limiting

## 📝 Lưu ý

1. **API có thể bị 502**: Nếu gặp lỗi, thử lại sau vài phút
2. **Rate limit tự động**: Module tự động xử lý rate limiting
3. **Dữ liệu từ 2020**: Bắt đầu lấy từ năm 2020
4. **Nguồn VCI**: Đang dùng nguồn VCI (khuyến nghị)

## 🎯 Kế hoạch tiếp theo (Optional)

1. **Backfill ratios**: chạy update lại cho các mã quan trọng nếu DB có các row ratios cũ bị null
2. **Bổ sung metrics đặc thù ngành** (ngân hàng/BĐS/tech) khi có nguồn dữ liệu
3. **UI nâng cao**: chart + so sánh theo ngành

## ✅ Đã sẵn sàng!

**BẠN CÓ THỂ BẮT ĐẦU LOAD DATA NGAY BÂY GIỜ!**

```bash
# Quick test với 1 symbol
python3 << 'EOF'
from stock_database import StockDatabase
from stock_database.paths import default_db_path

with StockDatabase(str(default_db_path())) as db:
    results = db.update_all_financial_reports('VCB', period='year')
    print(f"✅ Loaded {sum(results.values())} records for VCB")
EOF
```

## 📌 DB chuẩn (khuyến nghị)

- DB mặc định: `vietnam_stocks.db` (tại project root, chứa cả giá + thông tin doanh nghiệp + báo cáo tài chính).
- File `stock_database/vietnam_stocks.db` hiện là DB rỗng (chỉ có schema), không dùng để chạy production.
- Có thể override đường dẫn DB bằng biến môi trường `VIETNAM_STOCK_DB_PATH` (hoặc `VSW_DB_PATH`).

Chúc bạn sử dụng hiệu quả! 🎉
