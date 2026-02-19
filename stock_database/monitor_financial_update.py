#!/usr/bin/env python3
"""
Script theo dõi quá trình cập nhật báo cáo tài chính
- Monitor log real-time
- Phát hiện rate limit violation
- Tự động cảnh báo và đề xuất điều chỉnh
"""

import re
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, deque

# Cấu hình
LOG_FILE_PATTERN = "financial_update.log"  # Log file name
CHECK_INTERVAL = 60  # Check every 60 seconds
RATE_LIMIT_WARNING = 25  # Cảnh báo nếu > 25 req/phút
RATE_LIMIT_CRITICAL = 30  # Critical nếu > 30 req/phút

class FinancialUpdateMonitor:
    """Monitor quá trình update báo cáo tài chính"""

    def __init__(self, log_file: str = None):
        self.log_file = log_file or LOG_FILE_PATTERN
        self.request_times = deque(maxlen=100)  # Lưu 100 requests gần nhất
        self.batch_count = 0
        self.symbol_count = 0
        self.error_count = 0
        self.rate_limit_count = 0
        self.start_time = datetime.now()

        # Statistics theo batch
        self.batch_stats = defaultdict(lambda: {
            'requests': 0,
            'symbols': 0,
            'errors': 0,
            'start_time': None,
            'end_time': None
        })

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('monitor_log.txt', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def parse_log_line(self, line: str) -> dict:
        """
        Parse một dòng log

        Returns:
            dict: Parsed info bao gồm timestamp, level, message, etc.
        """
        # Pattern cho timestamp: 2025-01-15 10:30:45,123
        ts_pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})'
        # Pattern cho các info quan trọng
        patterns = {
            'batch_start': r'BATCH (\d+)/(\d+)',
            'symbol_complete': r'([A-Z]{3,5}): (\d+) records',
            'symbol_skip': r'([A-Z]{3,5}): Skipped',
            'symbol_error': r'([A-Z]{3,5}): Error',
            'rate_limit': r'Rate limit|quá nhiều request|thử lại sau',
        }

        info = {
            'timestamp': None,
            'batch': None,
            'symbol': None,
            'records': 0,
            'skipped': False,
            'error': False,
            'rate_limit': False
        }

        # Extract timestamp
        ts_match = re.search(ts_pattern, line)
        if ts_match:
            try:
                info['timestamp'] = datetime.strptime(ts_match.group(1), '%Y-%m-%d %H:%M:%S')
            except:
                info['timestamp'] = datetime.now()

        # Detect batch start
        batch_match = re.search(patterns['batch_start'], line)
        if batch_match:
            info['batch'] = int(batch_match.group(1))
            self.batch_count = max(self.batch_count, info['batch'])

        # Detect symbol completion
        symbol_complete = re.search(patterns['symbol_complete'], line)
        if symbol_complete:
            info['symbol'] = symbol_complete.group(1)
            info['records'] = int(symbol_complete.group(2))
            self.symbol_count += 1

        # Detect symbol skip
        symbol_skip = re.search(patterns['symbol_skip'], line)
        if symbol_skip:
            info['symbol'] = symbol_skip.group(1)
            info['skipped'] = True

        # Detect symbol error
        symbol_error = re.search(patterns['symbol_error'], line)
        if symbol_error:
            info['symbol'] = symbol_error.group(1)
            info['error'] = True
            self.error_count += 1

        # Detect rate limit
        if re.search(patterns['rate_limit'], line, re.IGNORECASE):
            info['rate_limit'] = True
            self.rate_limit_count += 1

        return info

    def analyze_rate_limit(self) -> dict:
        """
        Phân tích rate limit từ request_times

        Returns:
            dict: Statistics về request rate
        """
        now = datetime.now()

        # Tính requests trong 1 phút gần nhất
        one_min_ago = now - timedelta(minutes=1)
        req_last_min = [t for t in self.request_times if t > one_min_ago]

        # Tính requests trong 5 phút gần nhất
        five_min_ago = now - timedelta(minutes=5)
        req_last_five_min = [t for t in self.request_times if t > five_min_ago]

        return {
            'requests_per_minute': len(req_last_min),
            'requests_per_five_minutes': len(req_last_five_min),
            'total_requests': len(self.request_times),
            'status': self._get_rate_limit_status(len(req_last_min))
        }

    def _get_rate_limit_status(self, rpm: int) -> str:
        """Get status based on requests per minute"""
        if rpm >= RATE_LIMIT_CRITICAL:
            return '🔴 CRITICAL'
        elif rpm >= RATE_LIMIT_WARNING:
            return '🟡 WARNING'
        else:
            return '🟢 OK'

    def print_dashboard(self):
        """In dashboard hiển thị progress"""
        stats = self.analyze_rate_limit()
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60

        print("\n" + "="*80)
        print(f"📊 FINANCIAL UPDATE MONITOR - {datetime.now().strftime('%H:%M:%S')}")
        print("="*80)

        # Progress
        print(f"\n📈 PROGRESS:")
        print(f"  ├─ Batches completed: {self.batch_count}")
        print(f"  ├─ Symbols processed: {self.symbol_count}")
        print(f"  ├─ Errors: {self.error_count}")
        print(f"  └─ Rate limit hits: {self.rate_limit_count}")

        # Rate Limit
        print(f"\n⚡ RATE LIMIT:")
        print(f"  ├─ Requests/phút: {stats['requests_per_minute']}/30")
        print(f"  ├─ Status: {stats['status']}")
        print(f"  └─ Total requests: {stats['total_requests']}")

        # Timing
        print(f"\n⏱️  TIMING:")
        print(f"  ├─ Elapsed: {elapsed:.1f} minutes")
        if self.symbol_count > 0:
            avg_time = elapsed / self.symbol_count
            print(f"  └─ Avg/symbol: {avg_time:.2f} minutes")

        # Warnings
        if stats['requests_per_minute'] >= RATE_LIMIT_WARNING:
            print(f"\n⚠️  WARNING: Request rate cao!")
            print(f"   → Current: {stats['requests_per_minute']} req/phút")
            print(f"   → Limit: 30 req/phút")

        if stats['requests_per_minute'] >= RATE_LIMIT_CRITICAL:
            print(f"\n🔴 CRITICAL: Đạt giới hạn rate limit!")
            print(f"   → Nên giảm requests_per_minute xuống 25")
            print(f"   → Hoặc tăng batch delay lên 150s")

        if self.rate_limit_count > 0:
            print(f"\n🚨 RATE LIMIT VIOLATION DETECTED!")
            print(f"   → Số lần vi phạm: {self.rate_limit_count}")
            print(f"   → Khuyên nghị:")
            print(f"      1. Dừng process hiện tại")
            print(f"      2. Giảm requests_per_minute xuống 20-25")
            print(f"      3. Tăng pause_between_batches lên 150-180s")
            print(f"      4. Chạy lại sau 5-10 phút")

        print("="*80 + "\n")

    def monitor_file(self):
        """Monitor log file và hiển thị progress"""
        self.logger.info("🚀 Bắt đầu monitor financial update process...")

        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                # Move to end of file
                f.seek(0, 2)

                print(f"📂 Monitoring log file: {self.log_file}")
                print(f"⏱️  Check interval: {CHECK_INTERVAL}s")
                print(f"🔄 Press Ctrl+C to stop\n")

                while True:
                    line = f.readline()

                    if line:
                        # Parse log line
                        info = self.parse_log_line(line)
                        if info['timestamp']:
                            self.request_times.append(info['timestamp'])

                        # Print important lines
                        if any([info['batch'], info['symbol'], info['error'], info['rate_limit']]):
                            print(f"{line.strip()}")

                    else:
                        # No new lines, wait and print dashboard
                        time.sleep(CHECK_INTERVAL)
                        self.print_dashboard()

                        # Check file size
                        f.seek(0, 2)  # Move to end

        except KeyboardInterrupt:
            self.logger.info("\n\n⚠️  Monitor stopped by user")
            self.print_final_report()

        except FileNotFoundError:
            self.logger.error(f"❌ Không tìm thấy log file: {self.log_file}")
            self.logger.info(f"💡 Gợi ý: Đảm bảo file đang được ghi log")

        except Exception as e:
            self.logger.error(f"❌ Lỗi monitor: {e}")

    def print_final_report(self):
        """In báo cáo cuối cùng"""
        stats = self.analyze_rate_limit()
        elapsed = (datetime.now() - self.start_time).total_seconds() / 60

        print("\n" + "="*80)
        print("📊 FINAL REPORT")
        print("="*80)

        print(f"\n📈 SUMMARY:")
        print(f"  ├─ Total batches: {self.batch_count}")
        print(f"  ├─ Total symbols: {self.symbol_count}")
        print(f"  ├─ Errors: {self.error_count}")
        print(f"  ├─ Rate limit hits: {self.rate_limit_count}")
        print(f"  └─ Total time: {elapsed:.1f} minutes")

        print(f"\n⚡ RATE LIMIT STATISTICS:")
        print(f"  ├─ Peak requests/phút: {stats['requests_per_minute']}/30")
        print(f"  ├─ Total requests: {stats['total_requests']}")
        print(f"  └─ Status: {stats['status']}")

        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")

        if self.rate_limit_count > 0:
            print(f"  🔴 CÓ VI PHẠM RATE LIMIT:")
            print(f"     1. Giảm requests_per_minute: 30 → 20-25")
            print(f"     2. Tăng pause_between_batches: 120s → 150-180s")
            print(f"     3. Giảm batch_size: 5 → 3-4 symbols")
        elif stats['requests_per_minute'] >= RATE_LIMIT_WARNING:
            print(f"  🟡 GẦN GIỚI HẠN:")
            print(f"     1. Monitor chặt chẽ hơn")
            print(f"     2. Có thể giảm nhẹ xuống 25 req/phút")
        else:
            print(f"  🟢 TỐT:")
            print(f"     1. Cấu hình hiện tại ổn định")
            print(f"     2. Có thể tăng nhẹ nếu muốn")

        print("="*80 + "\n")


def main():
    """Main function"""
    import sys

    log_file = sys.argv[1] if len(sys.argv) > 1 else LOG_FILE_PATTERN

    print("🚀 Financial Update Monitor")
    print("="*80)
    print(f"Log file: {log_file}")
    print(f"Check interval: {CHECK_INTERVAL}s")
    print(f"Rate limit warning: {RATE_LIMIT_WARNING} req/phút")
    print(f"Rate limit critical: {RATE_LIMIT_CRITICAL} req/phút")
    print("="*80 + "\n")

    monitor = FinancialUpdateMonitor(log_file)
    monitor.monitor_file()


if __name__ == "__main__":
    main()
