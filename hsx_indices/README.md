# HSX Indices - Danh sách Chỉ số và Cổ phiển Thành viên

## Tổng quan
Đây là bộ dữ liệu các chỉ số HSX (Sở Giao dịch Chứng khoán TP.HCM) và danh sách cổ phiếu thành viên (constituents) của từng chỉ số.

## 📊 Kết quả

### Các chỉ số đã có dữ liệu constituents (6/14 chỉ số - 360 stocks):

| Mã | Tên chỉ số | Số lượng cổ phiếu | File |
|-----|------------|-------------------|------|
| **VN30** | VN30 Index - Chỉ số 30 công ty lớn nhất | 30 | `VN30_constituents.csv/json` |
| **VNREAL** | VN Real Estate Index - Chỉ số bất động sản | 41 | `VNREAL_constituents.csv/json` |
| **VNFIN** | VN Finance Index - Chỉ số tài chính | 40 | `VNFIN_constituents.csv/json` |
| **VNIND** | VN Industrials Index - Chỉ số công nghiệp | 76 | `VNIND_constituents.csv/json` |
| **VNMID** | VN Mid Cap Index - Chỉ số vốn hóa trung bình | 75 | `VNMID_constituents.csv/json` |
| **VNALL** | VN All Share - Chỉ số tất cả cổ phiếu | 98 | `VNALL_constituents.csv/json` |

### Các chỉ số chưa có dữ liệu (8 chỉ số):
- **VNUTIL** - VN Utilities Index (Chỉ số tiện ích)
- **VNENER** - VN Energy Index (Chỉ số năng lượng)
- **VNMAT** - VN Materials Index (Chỉ số vật liệu)
- **VNCON** - VN Consumer Staples Index (Chỉ số hàng tiêu dùng thiết yếu)
- **VNDIS** - VN Consumer Discretionary Index (Chỉ số hàng tiêu dùng xa xỉ)
- **VNHEAL** - VN Healthcare Index (Chỉ số y tế)
- **VNTech** - VN Technology Index (Chỉ số công nghệ)
- **VNSML** - VN Small Cap Index (Chỉ số vốn hóa nhỏ)

## 📁 Cấu trúc thư mục

```
hsx_indices/
├── constituents/                          # Folder chứa data từng chỉ số
│   ├── VN30_constituents.csv             # 30 stocks
│   ├── VN30_constituents.json
│   ├── VNREAL_constituents.csv           # 41 stocks
│   ├── VNREAL_constituents.json
│   ├── VNFIN_constituents.csv            # 40 stocks
│   ├── VNFIN_constituents.json
│   ├── VNIND_constituents.csv            # 76 stocks
│   ├── VNIND_constituents.json
│   ├── VNMID_constituents.csv            # 75 stocks
│   ├── VNMID_constituents.json
│   ├── VNALL_constituents.csv            # 98 stocks
│   ├── VNALL_constituents.json
│   ├── final_summary.csv                 # Tổng hợp tất cả
│   └── final_summary.json
├── hsx_indices_manual.csv                # Danh sách 16 chỉ số
├── hsx_indices_manual.json
└── README.md                              # File này
```

## 💡 Cách sử dụng

### Python
```python
import pandas as pd

# Đọc danh sách VN30
vn30 = pd.read_csv('hsx_indices/constituents/VN30_constituents.csv')
print(vn30.head())

# Đọc tất cả cổ phiếu VNALL
vnall = pd.read_csv('hsx_indices/constituents/VNALL_constituents.csv')
print(vnall['ticker'].tolist())

# Đọc summary
summary = pd.read_csv('hsx_indices/constituents/final_summary.csv')
print(summary)
```

### JavaScript/Node.js
```javascript
// Đọc file JSON
const fs = require('fs');
const vn30 = JSON.parse(fs.readFileSync('hsx_indices/constituents/VN30_constituents.json', 'utf8'));
console.log(vn30);
```

### CSV/Excel
Mở trực tiếp file `.csv` bằng Excel, Google Sheets, hoặc bất kỳ tool nào hỗ trợ CSV.

## 📌 Ghi chú

- **Nguồn dữ liệu**: TradingView, Investing.com
- **Ngày cập nhật**: Xem trong file CSV (cột `updated_date`)
- **Tổng số**: 360 cổ phiếu duy nhất (có một số trùng lặp giữa các chỉ số)
- **8 chỉ số không có data**: Không có sẵn trên TradingView, cần lấy từ nguồn khác (HSX, SSI, VNDirect, v.v.)

## 🔍 Tìm kiếm

```bash
# Liệt kê tất cả files
ls -la hsx_indices/constituents/

# Xem summary
cat hsx_indices/constituents/final_summary.csv

# Đếm số lượng stocks trong mỗi chỉ số
wc -l hsx_indices/constituents/*.csv
```

---
*Created on 2025-12-23*
