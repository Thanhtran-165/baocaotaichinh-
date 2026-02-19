# 📊 Financial Update Monitor - Quick Start Guide

## 🎯 Tóm tắt nhanh

**Monitor giúp bạn theo dõi quá trình update real-time và phát hiện rate limit violation!**

```bash
# Chạy CẢ HAI (update + monitor) song song
cd "<project-root>"
python3 stock_database/run_update_with_monitor.py
```

---

## 📂 Files đã tạo

```
stock_database/
├── financial_reports_updater.py     # ✅ Updated - Ghi log ra file
├── monitor_financial_update.py      # ✅ NEW - Monitor script
├── run_update_with_monitor.py       # ✅ NEW - Wrapper script
├── test_monitor.py                  # ✅ NEW - Test script
├── MONITOR_GUIDE.md                 # ✅ NEW - Hướng dẫn chi tiết
logs/
└── financial_update.log             # ✅ Auto-created - Log file
```

---

## 🚀 3 Cách sử dụng

### Cách 1: Chạy song song (Khuyên nghị nhất) ✅

**Một command cho tất cả:**
```bash
cd "<project-root>"
python3 stock_database/run_update_with_monitor.py
```

**Kết quả:**
- Process 1: Financial Update CLI
- Process 2: Monitor (auto-start)
- Dashboard hiển thị mỗi 60s
- Tự cảnh báo nếu có vấn đề

---

### Cách 2: Chạy riêng lẻ

**Terminal 1 - Update:**
```bash
cd "<project-root>"
python3 -m stock_database.financial_reports_updater
```

**Terminal 2 - Monitor (mở mới):**
```bash
cd "<project-root>"
python3 stock_database/monitor_financial_update.py logs/financial_update.log
```

---

### Cách 3: Test trước khi chạy thật

```bash
# Test monitor với dummy data
cd "<project-root>"
python3 stock_database/test_monitor.py

# Xong thì test monitor đọc log
python3 stock_database/monitor_financial_update.py logs/financial_update.log
```

---

## 📊 Monitor Dashboard

Monitor sẽ hiển thị dashboard mỗi **60 giây**:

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

## 🚨 Alert Levels

### 🟢 OK (An toàn)
- **Requests/phút:** < 25
- **Hành động:** Không cần làm gì

### 🟡 WARNING (Cảnh báo)
- **Requests/phút:** 25-29
- **Hành động:** Monitor chặt chẽ hơn, chuẩn bị giảm

### 🔴 CRITICAL (Nguy hiểm)
- **Requests/phút:** ≥ 30
- **Hành động:** **DỪNG NGAY!** Điều chỉnh cấu hình

---

## 🔧 Khi có vấn đề

### BƯỚC 1: Dừng process

```bash
# Terminal 1: Nhấn Ctrl+C để dừng update
# Terminal 2: Monitor sẽ tự dừng sau 1-2 phút
# Hoặc Ctrl+C ở terminal 2
```

### BƯỚC 2: Điều chỉnh cấu hình

Mở `stock_database/financial_reports_updater.py`, thay đổi:

```python
# Line 166: Giảm requests/phút
requests_per_minute: int = 30,  # → 25 hoặc 20

# Line 181: Tăng delay
self.rate_limit_delay = max(2.0, ...)  # → max(2.5, ...) hoặc max(3.0, ...)

# Line 790: Giảm batch size
batch_size: int = 5,  # → 3

# Line 791: Tăng pause
pause_between_batches: int = 120  # → 150 hoặc 180
```

### BƯỚC 3: Chạy lại sau 5-10 phút

```bash
# Đợi để VCI reset rate limit
python3 stock_database/run_update_with_monitor.py
```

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

**Issue: Monitor không tìm thấy log file**
```
❌ Không tìm thấy log file: logs/financial_update.log
```
→ Đảm bảo update process đã start

**Issue: Dashboard hiển thị 0 req/phút**
→ Normal, log chưa có đủ data. Đợi 1-2 phút.

**Issue: Rate limit hit ngay batch đầu**
→ Giảm `requests_per_minute` xuống 20-25

---

## 📖 Tham khảo

- **Hướng dẫn chi tiết:** `stock_database/MONITOR_GUIDE.md`
- **Test monitor:** `python3 stock_database/test_monitor.py`
- **Monitor log:** `monitor_log.txt` (auto-created)

---

## 🎯 Workflow khuyến nghị

### Lần đầu (100% update):

```bash
# 1. Chạy với monitor
python3 stock_database/run_update_with_monitor.py

# 2. Check monitor dashboard mỗi 10 phút
#    - 🟢 OK: Tiếp tục
#    - 🟡 WARNING: Log lại, monitor kỹ hơn
#    - 🔴 CRITICAL: Dừng ngay, điều chỉnh

# 3. Sau khi hoàn thành, xem final report trong terminal
```

### Lần sau (SMART UPDATE - 70% skip):

```bash
# Chạy như bình thường
python3 stock_database/run_update_with_monitor.py

# Monitor vẫn track progress nhưng nhanh hơn nhiều
# (vì 70% symbols được skip)
```

---

## 🎉 Xong!

Bạn đã sẵn sàng:

1. ✅ Chạy update với monitor song song
2. ✅ Theo dõi progress real-time
3. ✅ Phát hiện issues sớm
4. ✅ Điều chỉnh khi cần
5. ✅ Tối ưu dựa trên thực tế

**Chúc update thành công! 🚀**

---

## 📞 Cần giúp đỡ?

1. **Test monitor trước:** `python3 stock_database/test_monitor.py`
2. **Xem log file:** `cat logs/financial_update.log`
3. **Đọc hướng dẫn chi tiết:** `cat stock_database/MONITOR_GUIDE.md`

---

**Created:** 2025-12-24
**Version:** 1.0 (CONSERVATIVE - 30 req/phút, 5 symbols/batch, 120s pause)
