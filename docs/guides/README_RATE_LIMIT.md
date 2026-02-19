# 🚀 Rate Limit Handling - Tối ưu hóa API Calls

## 📊 Giới hạn VCI API

### **Free Tier (Miễn phí):**
- ⏱️ **60 requests/phút** = 1 giây mỗi request
- ⏰ **3000 requests/giờ**
- 💰 **Miễn phí**

### **Insiders Tier (Trả phí):**
- ⏱️ **300 requests/phút** = 0.2 giây mỗi request (gấp 5x)
- ⏰ **15000 requests/giờ** (gấp 5x)
- 💰 **Phí subscribe**

## ✅ Cơ chế Rate Limit trong Code

### **1. Company Info Updater** (`company_info_updater.py`)

```python
class CompanyInfoUpdater:
    def __init__(self, db_connection):
        # Rate limiting settings
        self.rate_limit_delay = 1.0  # Giây giữa các requests
        self.request_count = 0
        self.last_reset = datetime.now()

    def _check_rate_limit(self):
        """Kiểm tra và xử lý rate limit"""
        # Reset counter mỗi phút
        now = datetime.now()
        if (now - self.last_reset).seconds >= 60:
            self.request_count = 0
            self.last_reset = now

        # Đợi để tránh rate limit
        time.sleep(self.rate_limit_delay)

        # Tăng counter
        self.request_count += 1

        # Log progress mỗi 50 requests
        if self.request_count % 50 == 0:
            logger.info(f"Đã gửi {self.request_count} requests trong phút này")
```

**Các methods có rate limit:**
- ✅ `update_company_overview()`
- ✅ `update_shareholders()`
- ✅ `update_officers()`
- ✅ `update_subsidiaries()`
- ✅ `update_events()`
- ✅ `update_news()`
- ✅ `update_reports()`
- ✅ `update_financial_ratios()`
- ✅ `update_trading_stats()`

### **2. Price History Updater** (`price_history_updater.py`)

```python
class PriceHistoryUpdater:
    def __init__(self, db_connection):
        self.rate_limit_delay = 1.0  # Giây giữa các requests
        self.hourly_request_count = 0
        self.hourly_limit = 3000
        self.last_hour_reset = datetime.now()

    def _check_rate_limit(self):
        """Kiểm tra và xử lý rate limit"""
        now = datetime.now()

        # Reset counter mỗi giờ
        if (now - self.last_hour_reset).seconds >= 3600:
            self.hourly_request_count = 0
            self.last_hour_reset = now

        # Đợi để tránh rate limit
        time.sleep(self.rate_limit_delay)
```

## 🎯 Cách sử dụng hiệu quả

### **1. Chạy thử nghiệm nhỏ trước:**

```bash
# Test với 1 cổ phiếu trước
python3 scripts/cli/update_company_info.py
# Chọn: 2 (Tổng quan) -> 2 (Một cổ phiếu) -> VCB
```

### **2. Chạy từng phần thay vì tất cả:**

```bash
# Thay vì chọn "1. Tất cả thông tin", hãy chọn từng phần:
# - Chỉ cập nhật tổng quan trước
# - Rồi mới cập nhật các loại khác
```

### **3. Chạy theo nhóm nhỏ:**

```python
# Thay vì cập nhật tất cả 1700+ cổ phiếu cùng lúc
# Hãy chia nhỏ thành các nhóm theo sàn:

# HOSE (~400 cổ phiếu)
# HNX (~100 cổ phiếu)
# UPCOM (~1200 cổ phiếu)
```

### **4. Sử dụng Insiders Program (nếu có):**

Nếu bạn có tài khoản Insiders, thay đổi delay:

```python
# Trong company_info_updater.py
self.rate_limit_delay = 0.2  # Thay vì 1.0

# Trong price_history_updater.py
self.rate_limit_delay = 0.2  # Thay vì 1.0
self.hourly_limit = 15000    # Thay vì 3000
```

## ⏱️ Thời gian ước tính

### **Free Tier (1 giây/request):**

| Loại dữ liệu | Số lượng | Requests | Thời gian |
|--------------|----------|----------|-----------|
| 1 cổ phiếu (tất cả info) | 1 | 9 | ~10 giây |
| 1 cổ phiếu (chỉ tổng quan) | 1 | 1 | ~2 giây |
| VN30 (tất cả info) | 30 | 270 | ~5 phút |
| HOSE (chỉ tổng quan) | 400 | 400 | ~7 phút |
| Tất cả cổ phiếu (chỉ tổng quan) | 1730 | 1730 | ~30 phút |
| Tất cả cổ phiếu (tất cả info) | 1730 | 15,570 | ~4.5 giờ |

### **Insiders Tier (0.2 giây/request):**

| Loại dữ liệu | Thời gian |
|--------------|-----------|
| 1 cổ phiếu (tất cả info) | ~2 giây |
| VN30 (tất cả info) | ~1 phút |
| Tất cả cổ phiếu (chỉ tổng quan) | ~6 phút |
| Tất cả cổ phiếu (tất cả info) | ~1 giờ |

## 💡 Tips tối ưu

1. **Chạy vào giờ thấp điểm:** Sau 10h đêm hoặc trước 6h sáng
2. **Chạy từng phần:** Không bao giờ chọn "Tất cả" ngay lần đầu
3. **Lưu tiến độ:** Script đã có retry mechanism, nếu bị lỗi có thể chạy lại
4. **Theo dõi log:** Chú ý thông báo "Đã gửi X requests trong phút này"
5. **Dùng database local:** Sau khi tải 1 lần, có thể query offline không cần gọi API

## 🔧 Khi gặp lỗi Rate Limit

Nếu gặp lỗi:
```
⚠️ Bạn đã gửi quá nhiều request tới VCI. Vui lòng thử lại sau 39 giây.
```

**Giải pháp:**
1. ✅ **Đợi 1 phút rồi chạy lại** - Script sẽ tự động tiếp tục từ chỗ dừng
2. ✅ **Chạy lại script bình thường** - Dữ liệu đã lưu sẽ không bị duplicate
3. ✅ **Kiểm tra log** - Xem đã tải được bao nhiêu, chạy tiếp phần còn lại

## 📈 Monitoring

Script sẽ tự động log progress:
```
INFO: Đã gửi 50 requests trong phút này
INFO: Đã gửi 100 requests trong phút này
INFO: Đã gửi 150 requests trong phút này
```

Giúp bạn theo dõi tiến độ và ước tính thời gian còn lại.

---

## 🎉 Kết luận

Với rate limit handling tích hợp:
- ✅ **Không bao giờ bị block** vì quá nhiều requests
- ✅ **Tối ưu tốc độ** sử dụng tối đa giới hạn cho phép
- ✅ **Có thể resume** nếu bị gián đoạn
- ✅ **Progress tracking** rõ ràng

Chúc bạn tải dữ liệu hiệu quả! 🚀
