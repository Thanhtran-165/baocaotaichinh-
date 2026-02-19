# Báo cáo tài chính

Dự án Python để tải, lưu trữ và tra cứu báo cáo tài chính + dữ liệu cổ phiếu Việt Nam, sử dụng VNSTOCK API và SQLite.

## 🌐 Dữ liệu (SQLite DB)

Repo này public **code + tài liệu**. Các file database SQLite (`*.db`) quá lớn nên **không commit vào git**; thay vào đó chúng được đính kèm trong phần **Releases** của repo:

- `vietnam_stocks.db` — DB chính (giá + thông tin doanh nghiệp + báo cáo tài chính).
- `vietnam_stocks_liquidity_fixed_2026-02-18.db` — DB đã chạy bước sửa/guardrail cho semantics thanh khoản (liquidity) vào **2026-02-18**.

Cách dùng DB:
1) Tải 1 trong 2 file `.db` ở **Releases** và đặt tại project root, hoặc
2) Set biến môi trường `VSW_DB_PATH` trỏ tới file DB bạn tải về.

## 🎓 Tuyên bố học thuật & nghiên cứu

- Mục tiêu: phục vụ **học tập / nghiên cứu / minh hoạ pipeline dữ liệu**; **không phải** lời khuyên đầu tư hay khuyến nghị mua/bán.
- Dữ liệu lấy qua `vnstock`/`vnstock_data` (và các nguồn upstream như VCI…). Dữ liệu có thể thiếu/sai/lệch kỳ; vui lòng **đối chiếu với BCTC chính thức** trước mọi quyết định.
- Các artefact nghiên cứu & kiểm chứng trong repo:
  - Review tổng thể (2026-02-18): `docs/research/ACADEMIC_REVIEW_OVERALL.md`
  - Scorecard học thuật: `docs/research/ACADEMIC_SCORECARD.md`
  - Báo cáo chất lượng dữ liệu: `docs/reports/DATA_QUALITY_REPORT.md` + `outputs/qa_report_2026-02-18.txt`
  - Xem thêm: `docs/README.md`
  - Robustness/backtest: `outputs/robustness_suite_quality_value_2021_2025.md` + `outputs/backtest_factor_library_2021_2025.json`

## 🚀 Tính năng

- **Lưu trữ dữ liệu cổ phiếu**: Thông tin cơ bản, sàn giao dịch, chỉ số, ngành ICB
- **Thông tin doanh nghiệp**: Chi tiết 9 bảng dữ liệu (tổng quan, cổ đông, lãnh đạo, sự kiện, tin tức, báo cáo, tài chính, thống kê giao dịch, công ty con)
- **Cập nhật tự động**: Đồng bộ dữ liệu từ VNSTOCK API, tự động cập nhật 3 tháng/lần
- **Truy vấn linh hoạt**: Lọc cổ phiếu theo nhiều tiêu chí, tìm kiếm theo cổ đông/lãnh đạo
- **Thống kê chi tiết**: Báo cáo và thống kê thị trường, chỉ số tài chính
- **Xuất dữ liệu**: Hỗ trợ xuất ra Excel/CSV
- **Offline capability**: Làm việc không cần internet sau khi đã tải dữ liệu

## 📦 Cài đặt

### 1. Cài đặt thư viện
```bash
pip install -r requirements.txt
```

### 2. Kiểm tra project (doctor)
```bash
python3 scripts/doctor.py
```

### 3. Taxonomy chỉ số tài chính (theo ngành)
```bash
python3 scripts/cli/financial_taxonomy.py --summary --symbol VCB
python3 scripts/cli/financial_taxonomy.py --export outputs/financial_taxonomy.json
```

### 4. Web UI (GLM-style)
```bash
python3 scripts/cli/run_web.py --reload
```

Nếu DB không nằm ở default path, set env:
```bash
VSW_DB_PATH="/path/to/vietnam_stocks.db" python3 scripts/cli/run_web.py
```

Mở trình duyệt: `http://127.0.0.1:8008/`

### 5. Import module
```python
from stock_database import StockDatabase
```

## 🔧 Sử dụng cơ bản

### Khởi tạo database
```python
# Tạo database mới
db = StockDatabase('my_stocks.db')

# Sử dụng context manager (khuyến khích)
with StockDatabase('my_stocks.db') as db:
    # Code của bạn ở đây
    pass
```

### Cập nhật dữ liệu
```python
# Cập nhật tất cả dữ liệu từ API
results = db.update_all_data()
print(f"Đã cập nhật: {results}")

# Cập nhật riêng từng loại
db.update_stocks()        # Cập nhật danh sách cổ phiếu
db.update_exchanges()      # Cập nhật thông tin sàn
db.update_indices()        # Cập nhật chỉ số
db.update_industries()     # Cập nhật ngành
```

### Thông tin doanh nghiệp

#### Cập nhật thông tin doanh nghiệp
```python
# Cập nhật tất cả thông tin cho một mã
results = db.update_all_company_info("VNM")
print(f"Cập nhật {sum(results.values())} bản ghi")

# Cập nhật từng loại thông tin
db.update_company_overview("VNM")      # Thông tin tổng quan
db.update_shareholders("VNM")          # Cổ đông lớn
db.update_officers("VNM")              # Ban lãnh đạo
db.update_events("VNM")                # Sự kiện
db.update_news("VNM")                  # Tin tức
db.update_financial_ratios("VNM")      # Chỉ số tài chính

# Cập nhật tất cả công ty đang niêm yết
db.update_all_listed_companies_info()

# Cập nhật tự động (kiểm tra 3 tháng/lần)
db.check_and_auto_update()
```

#### Truy vấn thông tin doanh nghiệp
```python
# Thông tin tổng quan
overview = db.get_company_overview("VNM")

# Cổ đông lớn
shareholders = db.get_shareholders("VNM", limit=10)

# Ban lãnh đạo
officers = db.get_officers("VNM", filter_by="working")

# Chỉ số tài chính
financial = db.get_financial_ratios("VNM", year=2023)

# Tìm kiếm công ty theo cổ đông
companies = db.search_companies_by_shareholder("VinGroup")

# Tìm kiếm công ty theo lãnh đạo
companies = db.search_companies_by_officer("Nguyễn")

# Công ty có tin tức gần đây
companies = db.get_companies_with_recent_news(days=7)

# Xuất thông tin công ty ra file
db.export_company_info("VNM", "VNM_info.xlsx", format="excel")
```

### Truy vấn dữ liệu

#### Lấy tất cả cổ phiếu
```python
stocks = db.get_all_stocks()
print(stocks.head())
```

#### Lọc theo sàn giao dịch
```python
# Cổ phiếu HOSE
hose_stocks = db.get_stocks_by_exchange('HOSE')

# Cổ phiếu HNX
hnx_stocks = db.get_stocks_by_exchange('HNX')

# Cổ phiếu UPCOM
upcom_stocks = db.get_stocks_by_exchange('UPCOM')
```

#### Lọc theo chỉ số
```python
# Cổ phiếu VN30
vn30_stocks = db.get_stocks_by_index('VN30')

# Cổ phiếu VN100
vn100_stocks = db.get_stocks_by_index('VN100')

# Cổ phiếu HNX30
hnx30_stocks = db.get_stocks_by_index('HNX30')
```

#### Lọc theo ngành
```python
# Theo mã ngành ICB
bank_stocks = db.get_stocks_by_industry(icb_code='8300')

# Theo tên ngành
tech_stocks = db.get_stocks_by_industry(industry_name='Công nghệ')
```

#### Tìm kiếm cổ phiếu
```python
# Tìm kiếm tất cả
results = db.search_stocks('Vietcombank')

# Tìm theo mã
results = db.search_stocks('VCB', search_type='ticker')

# Tìm theo tên
results = db.search_stocks('Vietcombank', search_type='name')
```

#### Thông tin chi tiết
```python
# Thông tin một cổ phiếu
fpt_info = db.get_stock_info('FPT')
print(f"""
Ticker: {fpt_info['ticker']}
Tên công ty: {fpt_info['organ_name']}
Sàn: {fpt_info['exchanges']}
Chỉ số: {fpt_info['indices']}
Ngành: {fpt_info['icb_name3']}
""")
```

### Thống kê và báo cáo

#### Thống kê chung
```python
stats = db.get_stock_statistics()
print(f"Tổng cổ phiếu: {stats['total_stocks']}")
print(f"Theo sàn: {stats['by_exchange']}")
print(f"5 ngành lớn nhất: {list(stats['top_industries'].keys())[:5]}")
```

#### Danh sách sàn và chỉ số
```python
# Tất cả sàn
exchanges = db.get_all_exchanges()

# Tất cả chỉ số
indices = db.get_all_indices()

# Chỉ số theo nhóm
hose_indices = db.get_indices_by_group('HOSE Indices')
sector_indices = db.get_indices_by_group('Sector Indices')
```

## 📁 Cấu trúc project

```
stock_database/
├── __init__.py              # Import chính
├── stock_database.py         # Class chính
├── schema.py               # Định nghĩa database
├── data_updater.py         # Cập nhật dữ liệu từ API
└── query_manager.py        # Truy vấn dữ liệu

example_usage.py            # Ví dụ sử dụng
requirements.txt            # Thư viện cần thiết
README.md                  # Hướng dẫn
```

## 🗄️ Cấu trúc database

Module sử dụng 8 bảng chính:

- **stocks**: Thông tin cơ bản cổ phiếu
- **exchanges**: Danh sách sàn giao dịch
- **indices**: Danh sách chỉ số thị trường
- **industries**: Danh sách ngành ICB
- **stock_exchange**: Quan hệ cổ phiếu - sàn
- **stock_index**: Quan hệ cổ phiếu - chỉ số
- **stock_industry**: Quan hệ cổ phiếu - ngành
- **update_log**: Lịch sử cập nhật

## 🔄 Luồng hoạt động

1. **Khởi tạo**: Tạo database và các bảng
2. **Cập nhật**: Lấy dữ liệu từ VNSTOCK API
3. **Lưu trữ**: Lưu vào SQLite database
4. **Truy vấn**: Query dữ liệu theo nhu cầu
5. **Phân tích**: Sử dụng pandas để phân tích

## 📝 Ví dụ hoàn chỉnh

Xem file [`example_usage.py`](example_usage.py) để có ví dụ chi tiết về cách sử dụng module.

## ⚠️ Lưu ý

- Cần có kết nối internet để cập nhật dữ liệu lần đầu
- Dữ liệu từ VNSTOCK API có thể thay đổi theo thời gian
- Database được lưu local, có thể backup và chia sẻ
- Module sử dụng SQLite, không cần cài đặt database server

## 🛠️ Phát triển

### Thêm tính năng mới
1. Thêm phương thức vào class tương ứng
2. Cập nhật schema nếu cần
3. Thêm test case
4. Cập nhật documentation

### Debug
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📄 License

Module này được phát triển cho mục đích học tập và nghiên cứu.

## 🤝 Đóng góp

Mọi đóng góp và báo cáo lỗi đều được chào đón!
