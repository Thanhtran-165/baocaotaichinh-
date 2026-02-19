# Module Báo Cáo Tài Chính

Module báo cáo tài chính cho phép tải, lưu trữ và truy vấn dữ liệu báo cáo tài chính của các công ty niêm yết từ vnstock_data API.

## Các tính năng

- **Bảng cân đối kế toán** (Balance Sheet)
- **Báo cáo kết quả kinh doanh** (Income Statement)
- **Báo cáo lưu chuyển tiền tệ** (Cash Flow Statement)
- **Chỉ số tài chính** (Financial Ratios)

## Cài đặt

```bash
pip install vnstock_data
```

## Cấu trúc Database

Các bảng mới đã được thêm vào:

1. `financial_reports` - Bảng tổng hợp báo cáo tài chính
2. `balance_sheet` - Bảng cân đối kế toán
3. `income_statement` - Báo cáo kết quả kinh doanh
4. `cash_flow_statement` - Báo cáo lưu chuyển tiền tệ
5. `financial_ratios` - Chỉ số tài chính

## Sử dụng

### 1. Tải dữ liệu báo cáo tài chính

#### Cập nhật cho một mã cổ phiếu:

```python
from stock_database import StockDatabase

with StockDatabase('vietnam_stocks.db') as db:
    # Cập nhật tất cả báo cáo tài chính (mặc định: báo cáo năm)
    results = db.update_all_financial_reports('VCI')

    # Cập nhật báo cáo quý
    results = db.update_all_financial_reports('VCI', period='quarter')

    # Cập nhật từ nguồn MAS
    results = db.update_all_financial_reports('VCI', source='MAS')
```

#### Cập nhật từng loại báo cáo:

```python
with StockDatabase('vietnam_stocks.db') as db:
    # Bảng cân đối kế toán
    db.update_balance_sheet('VCI')

    # Báo cáo kết quả kinh doanh
    db.update_income_statement('VCI')

    # Báo cáo lưu chuyển tiền tệ
    db.update_cash_flow_statement('VCI')

    # Chỉ số tài chính
    db.update_financial_ratios('VCI')
```

### 2. Sử dụng Command Line

```bash
# Chạy script cập nhật với giao diện tương tác
python3 scripts/cli/update_financial_reports.py
```

Hoặc sử dụng trực tiếp module:

```bash
# Cập nhật cho một mã cụ thể
python3 -c "from stock_database import StockDatabase; db = StockDatabase('vietnam_stocks.db'); print(db.update_all_financial_reports('VCB'))"

# Hoặc chạy từ thư mục stock_database
python3 -m stock_database.financial_reports_updater
```

### 3. Truy vấn dữ liệu

#### Lấy tất cả báo cáo tài chính:

```python
with StockDatabase('vietnam_stocks.db') as db:
    # Lấy tất cả báo cáo
    reports = db.get_all_financial_reports('VCI')

    # Lấy báo cáo năm 2024
    reports = db.get_all_financial_reports('VCI', year=2024)

    # Lấy báo cáo quý 4 năm 2024
    reports = db.get_all_financial_reports('VCI', year=2024, quarter=4)
```

#### Lấy từng loại báo cáo:

```python
with StockDatabase('vietnam_stocks.db') as db:
    # Bảng cân đối kế toán
    balance_sheet = db.get_balance_sheet('VCI', year=2024)

    # Báo cáo kết quả kinh doanh
    income = db.get_income_statement('VCI', year=2024)

    # Báo cáo lưu chuyển tiền tệ
    cash_flow = db.get_cash_flow_statement('VCI', year=2024)

    # Chỉ số tài chính
    ratios = db.get_financial_ratios('VCI', year=2024)
```

#### Lấy báo cáo gần nhất:

```python
with StockDatabase('vietnam_stocks.db') as db:
    # Lấy tóm tắt tài chính
    summary = db.get_financial_summary('VCI')
    print(summary)
```

## Nguồn dữ liệu

Module hỗ trợ 2 nguồn dữ liệu:

### VCI (Khuyến nghị)
- Dữ liệu đồng nhất với vnstock
- Rate limit cao hơn
- Cấu trúc dữ liệu ổn định

```python
db.update_all_financial_reports('VCI', source='VCI')
```

### MAS
- Dữ liệu dạng bảng Excel
- Chi tiết hơn nhưng cấu trúc có thể thay đổi

```python
db.update_all_financial_reports('VCI', source='MAS')
```

## Kỳ báo cáo

### Báo cáo năm (year)
- Dữ liệu tổng hợp theo năm
- Phù hợp cho phân tích xu hướng dài hạn

```python
db.update_all_financial_reports('VCI', period='year')
```

### Báo cáo quý (quarter)
- Dữ liệu chi tiết theo quý
- Phù hợp cho phân tích ngắn hạn

```python
db.update_all_financial_reports('VCI', period='quarter')
```

## Chú ý

1. **Rate Limit**: VCI free tier có giới hạn 60 requests/phút và 3000 requests/giờ. Module đã tự động xử lý rate limiting với dual tracking (phút và giờ). Xem thêm [README_RATE_LIMITING.md](README_RATE_LIMITING.md).

2. **Tốc độ**: Tối ưu ~60 requests/phút với delay tự động 0.6-1.0 giây/request.

3. **Bắt đầu từ năm 2020**: Dữ liệu được lấy từ năm 2020 trở về hiện tại.

4. **Lưu trữ**: Mỗi bản ghi bao gồm cả dữ liệu đã map (cột riêng) và dữ liệu JSON đầy đủ trong cột `data_json`.

5. **Unique Constraint**: Mỗi symbol + report_type + period + year + quarter là unique. Dữ liệu mới sẽ overwrite dữ liệu cũ.

## Migration

Nếu bạn đã có database cũ, chạy script migration để tạo các bảng mới:

```bash
python3 scripts/cli/migrate_financial_reports.py
```

## Ví dụ sử dụng đầy đủ

```python
from stock_database import StockDatabase

# Cập nhật dữ liệu cho VN30
with StockDatabase('vietnam_stocks.db') as db:
    # Lấy danh sách VN30
    vn30_stocks = db.get_stocks_by_index('VN30')
    symbols = vn30_stocks['ticker'].tolist()

    # Cập nhật báo cáo năm cho tất cả
    for symbol in symbols:
        try:
            results = db.update_all_financial_reports(symbol, period='year')
            print(f"{symbol}: {sum(results.values())} bản ghi")
        except Exception as e:
            print(f"Lỗi {symbol}: {e}")

# Truy vấn và phân tích
with StockDatabase('vietnam_stocks.db') as db:
    # Lấy chỉ số tài chính gần nhất của VCB
    ratios = db.get_financial_ratios('VCB').head(1)

    if not ratios.empty:
        print(f"ROE: {ratios.iloc[0]['roe']}")
        print(f"P/E: {ratios.iloc[0]['price_to_earnings']}")
        print(f"EPS: {ratios.iloc[0]['eps_vnd']}")

    # So sánh ROE của các ngân hàng
    banks = ['VCB', 'TCB', 'MBB', 'BID']
    comparison = db.financial_query.compare_companies_by_ratio(
        banks, ratio_column='roe', limit=1
    )
    print(comparison)
```

## Lỗi thường gặp

### ImportError: No module named 'vnstock_data'
```bash
pip install vnstock_data
```

### Rate limit exceeded
- Module tự động đợi 1 giây giữa các requests
- Nếu vẫn gặp lỗi, hãy đợi vài phút trước khi thử lại

### Không có dữ liệu cho một số mã
- Một số mã cổ phiếu mới niêm yết có thể chưa có dữ liệu lịch sử
- Kiểm tra lại mã cổ phiếu và thử nguồn dữ liệu khác (MAS)
