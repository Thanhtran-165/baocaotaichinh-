#!/usr/bin/env python3
"""
Test script để verify rate limiting hoạt động đúng
Usage: python3 scripts/dev/test_rate_limiting.py
"""

import sys
import time
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
from stock_database.paths import default_db_path


def test_rate_limiting():
    """Test rate limiting với một số nhỏ symbols"""
    print("🧪 Test Rate Limiting")
    print("=" * 50)

    # Test với 5 symbols
    test_symbols = ['VCB', 'TCB', 'MBB', 'BID', 'VPB']

    print(f"\n📋 Testing với {len(test_symbols)} symbols ngân hàng...")
    print("⏱️  Mỗi symbol cần ~4 requests (4 báo cáo tài chính)")
    print(f"⏱️  Tổng: {len(test_symbols) * 4} requests")
    print(f"⏱️  Thời gian dự kiến: ~{len(test_symbols) * 4} giây với rate limit 60 req/min")

    start_time = time.time()

    try:
        with StockDatabase(str(default_db_path())) as db:
            for i, symbol in enumerate(test_symbols):
                print(f"\n📊 [{i+1}/{len(test_symbols)}] Updating {symbol}...")

                symbol_start = time.time()
                results = db.update_all_financial_reports(symbol, period='year')
                symbol_time = time.time() - symbol_start

                total = sum(results.values())
                print(f"  ✅ {symbol}: {total} records in {symbol_time:.1f}s")
                print(f"  📈 Chi tiết:")
                for report_type, count in results.items():
                    print(f"     - {report_type}: {count} records")

        end_time = time.time()
        total_time = end_time - start_time
        total_requests = len(test_symbols) * 4

        print("\n" + "=" * 50)
        print("📊 Kết quả Test:")
        print(f"  - Total time: {total_time:.1f}s ({total_time/60:.1f} minutes)")
        print(f"  - Total requests: ~{total_requests}")
        print(f"  - Average time per symbol: {total_time/len(test_symbols):.1f}s")
        print(f"  - Average time per request: {total_time/total_requests:.2f}s")
        print(f"  - Requests per second: {total_requests/total_time:.2f}")
        print(f"  - Requests per minute: {total_requests/total_time*60:.1f}")

        # Verify rate limit
        if total_requests / total_time * 60 <= 65:  # Cho phép margin 5 requests
            print("\n✅ Rate limiting hoạt động ĐÚNG!")
        else:
            print("\n⚠️  Cảnh báo: Tốc độ cao hơn mong đợi!")

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


def test_hourly_limit():
    """Test hourly limit tracking"""
    print("\n🧪 Test Hourly Limit Tracking")
    print("=" * 50)

    try:
        with StockDatabase(str(default_db_path())) as db:
            # Kiểm tra hourly counter
            if hasattr(db.financial_updater, 'hour_request_count'):
                print(f"  📊 Hourly request count: {db.financial_updater.hour_request_count}")
                print(f"  📊 Minute request count: {db.financial_updater.minute_request_count}")
                print(f"  ✅ Hourly limit tracking: ACTIVE")
            else:
                print(f"  ⚠️  Hourly limit tracking: NOT FOUND")

    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        return False

    return True


if __name__ == "__main__":
    print("🚀 Bắt đầu test rate limiting...\n")

    success = test_rate_limiting()

    if success:
        test_hourly_limit()
        print("\n🎉 Test hoàn thành!")

        print("\n💡 Gợi ý:")
        print("1. Nếu thời gian ~4-5s/request: Rate limiting hoạt động tốt")
        print("2. Nếu thời gian ~1s/request: Có thể đang không rate limit đúng")
        print("3. Kiểm tra logs để thấy 'Đã gửi X requests/phút, Y requests/giờ'")
    else:
        print("\n❌ Test thất bại!")

        print("\n💡 Gợi ý:")
        print("1. Kiểm tra kết nối internet")
        print("2. Kiểm tra vnstock_data đã cài đặt: pip install vnstock_data")
        print("3. Kiểm tra database đã migrate: python3 scripts/cli/migrate_financial_reports.py")
