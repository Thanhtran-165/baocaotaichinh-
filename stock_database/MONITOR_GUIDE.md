# 📊 Financial Update Monitor - Hướng dẫn sử dụng

## 🎯 Mục đích

Monitor giúp bạn:
- ✅ Theo dõi quá trình update real-time
- ✅ Phát hiện rate limit violation sớm
- ✅ Hiển thị progress dashboard mỗi 60s
- ✅ Cảnh báo và đề xuất điều chỉnh tự động

---

## 🚀 Cách sử dụng

### Option 1: Chạy Update với Monitor song song (Khuyên nghị)

```bash
# Terminal 1: Chạy cả 2 processes
cd "<project-root>"
python3 stock_database/run_update_with_monitor.py
```

**Monitor sẽ tự động:**
- Hiển thị dashboard mỗi 60 giây
- Cảnh báo nếu rate limit > 25 req/phút
- Critical alert nếu rate limit > 30 req/phút
- Đề xuất điều chỉnh nếu có vấn đề

---

### Option 2: Chạy Monitor độc lập (nếu update đang chạy)

```bash
# Terminal 2: Chỉ monitor
cd "<project-root>"
python3 stock_database/monitor_financial_update.py
```

---

### Option 3: Chạy Update bình thường, monitor sau

```bash
# Terminal 1: Chạy update
cd "<project-root>"
python3 -m stock_database.financial_reports_updater

# Terminal 2: Monitor log file (mở terminal mới)
cd "<project-root>"
python3 stock_database/monitor_financial_update.py logs/financial_update.log
```

---

## 📊 Monitor Dashboard

Monitor sẽ hiển thị dashboard mỗi 60 giây:

```
================================================================================
📊 FINANCIAL UPDATE MONITOR - 10:30:45
================================================================================

📈 PROGRESS:
  ├─ Batches completed: 15
  ├─ Symbols processed: 75
  ├─ Errors: 2
  └─ Rate limit hits: 0

⚡ RATE LIMIT:
  ├─ Requests/phút: 28/30
  ├─ Status: 🟡 WARNING
  └─ Total requests: 420

⏱️  TIMING:
  ├─ Elapsed: 45.2 minutes
  └─ Avg/symbol: 0.60 minutes

⚠️  WARNING: Request rate cao!
   → Current: 28 req/phút
   → Limit: 30 req/phút
================================================================================
```

---

## 🚨 Cảnh báo

### 🟢 OK (Green)
- Requests/phút < 25
- Không cần điều chỉnh

### 🟡 WARNING (Yellow)
- Requests/phút: 25-29
- Monitor: Cẩn thận
- Có thể cần giảm nhẹ

### 🔴 CRITICAL (Red)
- Requests/phút ≥ 30
- **DỪNG NGAY!**
- Cần điều chỉnh cấu hình

---

## 🔧 Điều chỉnh khi có vấn đề

### Nếu thấy WARNING (25-29 req/phút):

1. **Monitor chặt chẽ hơn** - Không cần dừng
2. **Log current settings** - Để phân tích sau
3. **Chuẩn bị giảm nếu cần** - Đừng đợi đến CRITICAL

### Nếu thấy CRITICAL (≥30 req/phút):

**BƯỚC 1: Dừng process ngay**
```bash
# Terminal 1: Nhấn Ctrl+C để dừng update
# Terminal 2: Monitor sẽ tự dừng
```

**BƯỚC 2: Điều chỉnh cấu hình**

Mở `stock_database/financial_reports_updater.py`:

```python
# Line 166: Giảm requests_per_minute
def __init__(self, db_connection, requests_per_minute: int = 30):  # → 25

# Line 181: Tăng delay
self.rate_limit_delay = max(2.0, 60.0 / requests_per_minute)  # → max(2.5, ...)

# Line 790: Giảm batch size
batch_size: int = 5,  # → 3

# Line 791: Tăng pause
pause_between_batches: int = 120  # → 150 hoặc 180
```

**BƯỚC 3: Chạy lại sau 5-10 phút**
```bash
# Đợi 5-10 phút để VCI reset rate limit
python3 stock_database/run_update_with_monitor.py
```

---

## 📈 Log Files

Monitor tạo 2 log files:

### 1. `logs/financial_update.log`
- Log từ update process
- Format: `timestamp - logger_name - level - message`
- Monitor đọc file này real-time

### 2. `monitor_log.txt`
- Log từ monitor process
- Dashboard snapshots
- Warnings và recommendations

---

## 💡 Tips

### ✅ Best Practices

1. **Luôn chạy monitor khi update**
   - Phát hiện vấn đề sớm
   - Không phải check log thủ công

2. **Check monitor mỗi 10 phút**
   - Dashboard refresh mỗi 60s
   - Dễ thấy trend

3. **Log final report**
   - Monitor tự in report khi dừng
   - Dùng để phân tích sau

### ⚠️ Common Issues

**Issue 1: Monitor không tìm thấy log file**
```
❌ Không tìm thấy log file: logs/financial_update.log
```
→ Giải pháp: Đảm bảo update process đã start và tạo log file

**Issue 2: Dashboard hiển thị 0 requests/phút**
→ Giải pháp: Normal, log chưa có đủ data. Đợi 1-2 phút.

**Issue 3: Rate limit hit ngay batch đầu**
→ Giải pháp: Giảm `requests_per_minute` xuống 20-25

---

## 🎯 Workflow khuyến nghị

### Lần đầu (Chưa có data):

```bash
# 1. Chạy với monitor
python3 stock_database/run_update_with_monitor.py

# 2. Monitor terminal sẽ hiển thị dashboard
#    - Check mỗi 10 phút
#    - Nếu có WARNING → Log lại
#    - Nếu có CRITICAL → Dừng và điều chỉnh

# 3. Sau khi hoàn thành, xem final report
#    - Total time
#    - Errors
#    - Recommendations
```

### Lần sau (Đã có data, SMART UPDATE):

```bash
# 1. Chạy như bình thường
python3 stock_database/run_update_with_monitor.py

# 2. Smart Update sẽ skip ~70% symbols
#    - Monitor vẫn track progress
#    - Nhưng ít errors hơn
```

---

## 📞 Troubleshooting

### Monitor không start?

```bash
# Check log file exists
ls -la logs/financial_update.log

# Check permissions
ls -la logs/

# Try running monitor manually
python3 stock_database/monitor_financial_update.py logs/financial_update.log
```

### Update bị lỗi nhưng monitor vẫn chạy?

- Normal! Monitor độc lập với update
- Monitor sẽ log errors trong dashboard
- Check `logs/financial_update.log` chi tiết

### Muốn dừng cả 2?

```bash
# Terminal 1: Nhấn Ctrl+C
# Terminal 2: Monitor sẽ tự dừng sau 1-2 phút
# Hoặc Ctrl+C ở terminal 2
```

---

## 🎉 Xong!

Bạn đã sẵn sàng để:
1. ✅ Chạy update với monitor song song
2. ✅ Theo dõi progress real-time
3. ✅ Phát hiện và fix issues sớm
4. ✅ Tối ưu cấu hình dựa trên thực tế

**Chúc bạn update thành công! 🚀**
