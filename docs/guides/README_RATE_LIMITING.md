# Rate Limiting - Tối ưu hóa tốc độ tải dữ liệu

## Tổng quan

Module đã được tối ưu hóa để sử dụng tối đa giới hạn rate limit của VCI API:
- **60 requests/phút** (1 giây mỗi request)
- **3000 requests/giờ** (50 requests/phút = 1.2 giây mỗi request)

## Cải tiến

### Trước khi tối ưu:
- Delay: 1.0 giây/request
- Tốc độ: ~60 requests/phút
- Chỉ theo dõi giới hạn phút

### Sau khi tối ưu:
- Delay: 0.6-1.0 giây/request (tự động điều chỉnh)
- Tốc độ: ~60 requests/phút (hoặc cao hơn nếu cấu hình)
- Theo dõi cả **giới hạn phút** (60) và **giới hạn giờ** (3000)
- Tự động buffer để tránh vượt quá giới hạn

## Chi tiết triển khai

### 1. Dual Rate Limiting

Tất cả các updaters hiện theo dõi cả 2 giới hạn:

```python
# Giới hạn phút
self.max_requests_per_minute = 60  # Có thể cấu hình
self.minute_request_count = 0
self.last_minute_reset = datetime.now()

# Giới hạn giờ
self.hourly_limit = 3000
self.hour_request_count = 0
self.last_hour_reset = datetime.now()
```

### 2. Tự động điều chỉnh delay

```python
# Delay tự động dựa trên requests_per_minute
self.rate_limit_delay = max(0.6, 60.0 / requests_per_minute)
```

- `requests_per_minute=60`: delay = 1.0s
- `requests_per_minute=100`: delay = 0.6s (tối thiểu)

### 3. Buffer an toàn

```python
# Giới hạn phút: dừng lúc 58/60 (buffer 2)
if self.minute_request_count >= self.max_requests_per_minute - 2:
    # Đợi hết phút

# Giới hạn giờ: dừng lúc 2800/3000 (buffer 200)
if self.hour_request_count >= 2800:
    # Đợi hết giờ
```

## Các Updaters đã được tối ưu

1. **CompanyInfoUpdater** - Thông tin doanh nghiệp
2. **EventsNewsUpdater** - Sự kiện & tin tức
3. **FinancialReportsUpdater** - Báo cáo tài chính
4. **PriceHistoryUpdater** - Giá lịch sử (đã có sẵn)

## Cấu hình

### Sử dụng mặc định (60 requests/phút):

```python
from stock_database import StockDatabase

with StockDatabase('vietnam_stocks.db') as db:
    # Tự động sử dụng 60 requests/phút
    db.update_all_financial_reports('VCB')
```

### Tăng tốc độ (nếu có tài khoản trả phí):

```python
from stock_database import StockDatabase
from stock_database.financial_reports_updater import FinancialReportsUpdater

# Tạo updater với tốc độ cao hơn
updater = FinancialReportsUpdater(conn, requests_per_minute=100)

# Hoặc qua StockDatabase (sẽ support trong version sau)
```

## Logging

Module tự động log progress mỗi 30 requests:

```
INFO: Đã gửi 30 requests/phút, 30 requests/giờ
INFO: Đã gửi 60 requests/phút, 60 requests/giờ
WARNING: Đạt giới hạn phút, đợi 5.2 giây...
```

## Xử lý khi đạt giới hạn

### Giới hạn phút:
```
WARNING: Đạt giới hạn phút, đợi 5.2 giây...
→ Reset counter về 0
→ Tiếp tục sau khi đợi
```

### Giới hạn giờ:
```
WARNING: Đạt giới hạn giờ, đợi 450 giây...
→ Reset counter về 0
→ Tiếp tục sau khi đợi
```

## Tốc độ thực tế

### Báo cáo tài chính (4 loại/symbol):

| Cấu hình | Delay | Requests/symbol | Thời gian cho 100 symbols |
|----------|-------|-----------------|---------------------------|
| Trước tối_opt | 1.0s | 4 requests | ~6.7 phút |
| Sau tối_opt (60/min) | 1.0s | 4 requests | ~6.7 phút |
| Sau tối_opt (100/min) | 0.6s | 4 requests | ~4 phút |

**Lưu ý**: Con số thực tế có thể khác do network latency và API response time.

## Lợi ích

1. **Không bị block**: Buffer an toàn đảm bảo không vượt quá giới hạn
2. **Tận dụng tối đa**: Sử dụng hết 60 requests/phút thay vì chỉ 50-55
3. **Theo dõi giới hạn giờ**: Tránh bị block sau nhiều requests
4. **Tự động phục hồi**: Khi đạt giới hạn, tự động đợi và tiếp tục
5. **Logging chi tiết**: Dễ debug và monitor

## Test & Verify

```bash
# Test với một số nhỏ symbols
python3 -c "
from stock_database import StockDatabase
import time

start = time.time()
with StockDatabase('vietnam_stocks.db') as db:
    db.update_all_financial_reports('VCB', period='year')
end = time.time()

print(f'Thời gian: {end - start:.1f}s cho 4 requests')
print(f'Tốc độ: {4 / (end - start):.2f} requests/s')
"
```

Kết quả mong đợi:
- ~4 giây cho 4 requests (1 request/s)
- Nếu nhanh hơn nhiều, có thể cần tăng delay
- Nếu chậm hơn, có thể do network

## Lưu ý quan trọng

1. **Respect rate limits**: Không cố tình tăng requests_per_minute quá cao
2. **Monitoring**: Theo dõi logs để đảm bảo không bị block
3. **Buffer**: Giữ buffer an toàn (2-5 requests) để tránh edge cases
4. **Testing**: Test với số lượng nhỏ trước khi chạy toàn bộ
5. **Error handling**: Nếu bị 429 (Too Many Requests), giảm tốc độ

## Troubleshooting

### Lỗi "Đạt giới hạn quá thường xuyên"

**Nguyên nhân**: Delay quá thấp hoặc buffer quá nhỏ

**Giải pháp**:
```python
# Tăng buffer trong code
if self.minute_request_count >= self.max_requests_per_minute - 5:  # Tăng từ 2 lên 5
    # ...
```

### Tốc độ không cải thiện

**Kiểm tra**:
1. Network latency (ping vnstocks.com)
2. API response time
3. Database write time

### Bị 429 Too Many Requests

**Giải pháp**:
1. Tạm giảm requests_per_minute xuống 50
2. Tăng buffer lên 10 requests
3. Đợi 1-2 tiếng trước khi thử lại

## Tương lai

Kế hoạch cải tiến:
1. [ ] Adaptive rate limiting (tự động điều chỉnh dựa trên 429 errors)
2. [ ] Parallel requests cho các symbols khác nhau (cần test kỹ)
3. [ ] Retry với exponential backoff
4. [ ] Cache để tránh requests trùng lặp
5. [ ] Priority queue cho các quan trọng
