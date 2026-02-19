# Hướng dẫn tải dữ liệu cổ phiếu Việt Nam

## Các file tải dữ liệu

### 1. `scripts/cli/start_data_loading.py` - File chính để bắt đầu
File này cung cấp menu lựa chọn loại dữ liệu cần tải:
- **Lựa chọn 1**: Tải danh sách cổ phiếu (thông tin cơ bản)
- **Lựa chọn 2**: Tải dữ liệu giá lịch sử
- **Lựa chọn 3**: Tải thông tin doanh nghiệp  
- **Lựa chọn 4**: Tải tất cả (cơ bản + giá + doanh nghiệp)
- **Lựa chọn 5-7**: Các chế độ update mở rộng (static/realtime/daily)

**Cách sử dụng:**
```bash
python3 scripts/cli/start_data_loading.py
```

### 2. `scripts/cli/update_price_history.py` - Wrapper tải dữ liệu giá lịch sử
Chạy CLI của `stock_database.price_history_updater` (có menu lựa chọn).

**Cách sử dụng:**
```bash
python3 scripts/cli/update_price_history.py
```

### 2b. `scripts/cli/fill_price_history.py` - Backfill + nạp giá theo ngày (chạy nền)
Script này phù hợp khi bạn muốn:
- **Backfill** giá từ “quý sớm nhất có trong dữ liệu BCTC” → đến “quý mới nhất” (độ dài giá khớp độ dài BCTC)
- Sau đó chạy **daily** để nạp thêm giá mới mỗi ngày

**Chạy backfill (1 lần):**
```bash
python3 scripts/cli/fill_price_history.py --mode backfill
```

**Chạy nạp theo ngày (có thể chạy nền, resume):**
```bash
python3 scripts/cli/fill_price_history.py --mode daily --resume
```

Log/state được lưu tại thư mục `logs/` của project.

### 3. `scripts/cli/update_company_info.py` - Wrapper tải thông tin doanh nghiệp
Chạy CLI của `stock_database.company_info_updater` (có menu lựa chọn).

**Cách sử dụng:**
```bash
python3 scripts/cli/update_company_info.py
```

## Đồng bộ rổ chỉ số + sector (từ dự án lớn)

Nếu bạn đang chạy daily driver ở project lớn (có tạo DB HOSE monthly snapshot), có thể đồng bộ:
- **Index membership** (VN30/VN100/...)
- **Sector members**

Chạy:
```bash
python3 scripts/cli/sync_hose_membership.py
```

## Thứ tự đề xuất tải dữ liệu

1. **Bước 1**: Chạy `scripts/cli/start_data_loading.py` → Lựa chọn 1 (tải danh sách cổ phiếu)
2. **Bước 2**: Chạy `scripts/cli/update_price_history.py` (hoặc trong `scripts/cli/start_data_loading.py` chọn lựa chọn 2)
3. **Bước 3**: Chạy `scripts/cli/update_company_info.py` (hoặc trong `scripts/cli/start_data_loading.py` chọn lựa chọn 3)

Hoặc đơn giản là chạy `scripts/cli/start_data_loading.py` → Lựa chọn 4 (tải tất cả)

## Lưu ý quan trọng

- **Thời gian tải**: Tải tất cả dữ liệu có thể mất nhiều thời gian (vài giờ)
- **Kết nối internet**: Cần kết nối internet ổn định
- **API limits**: Có thể bị giới hạn bởi API, cần chờ nếu gặp lỗi
- **Database**: Tất cả dữ liệu được lưu vào file `vietnam_stocks.db`

## Gợi ý cho người dùng low-tech

1. **Bắt đầu đơn giản**: Chạy `scripts/cli/start_data_loading.py` và chọn lựa chọn 1 trước
2. **Tải từng phần**: Sau khi có danh sách cổ phiếu, dùng `scripts/cli/update_company_info.py` để tải thông tin cho vài cổ phiếu quan trọng
3. **Kiểm tra kết quả**: Sau mỗi lần tải, kiểm tra thống kê database để xem đã tải được bao nhiêu

## Các lỗi thường gặp

1. **Lỗi API**: Thử lại sau vài phút
2. **Lỗi kết nối**: Kiểm tra internet
3. **Lỗi thư viện**: Chạy `pip install -r requirements.txt`
4. **Database lỗi**: Xóa file `vietnam_stocks.db` và bắt đầu lại

## Thống kê database hiện tại

Để xem thống kê database hiện tại, có thể chạy:
```python
from stock_database import StockDatabase
from stock_database.paths import default_db_path

with StockDatabase(str(default_db_path())) as db:
    stats = db.get_database_stats()
    for table, count in stats.items():
        print(f"{table}: {count} bản ghi")
```
