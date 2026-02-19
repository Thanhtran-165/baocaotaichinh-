"""
Module cập nhật Events & News (Realtime data) từ VNSTOCK API vào database
Dữ liệu này cần được cập nhật hàng ngày vì là realtime data
"""

import pandas as pd
import logging
import time
from typing import List, Dict
from datetime import datetime
try:
    from vnstock import Company
except ImportError:
    print("Cần cài đặt vnstock: pip install vnstock")
    Company = None

logger = logging.getLogger(__name__)


class EventsNewsUpdater:
    """
    Class chịu trách nhiệm cập nhật Events & News (realtime data) từ VNSTOCK API
    """

    def __init__(self, db_connection, requests_per_minute: int = 60):
        """
        Khởi tạo updater

        Args:
            db_connection: Kết nối database SQLite
            requests_per_minute: Số requests tối đa mỗi phút (mặc định 60 cho VCI free)
        """
        self.conn = db_connection

        # Rate limiting settings
        # Giới hạn VCI:
        #   - 60 requests/phút (1 giây mỗi request)
        #   - 3000 requests/giờ (50 requests/phút = 1.2 giây mỗi request)
        # Để an toàn, ta dùng 0.9 giây để ~66 requests/phút (dưới cả 2 giới hạn)
        self.max_requests_per_minute = requests_per_minute
        self.rate_limit_delay = max(0.6, 60.0 / requests_per_minute)  # Tối thiểu 0.6s

        # Track both per-minute and per-hour limits
        self.minute_request_count = 0
        self.hour_request_count = 0
        self.last_minute_reset = datetime.now()
        self.last_hour_reset = datetime.now()

        if not Company:
            raise ImportError("Không thể import vnstock. Vui lòng cài đặt: pip install vnstock")

    def _check_rate_limit(self):
        """
        Kiểm tra và xử lý rate limit
        Giới hạn: 60 requests/phút và 3000 requests/giờ
        """
        now = datetime.now()

        # Reset counter mỗi phút
        time_since_minute_reset = (now - self.last_minute_reset).total_seconds()
        if time_since_minute_reset >= 60:
            self.minute_request_count = 0
            self.last_minute_reset = now

        # Reset counter mỗi giờ
        time_since_hour_reset = (now - self.last_hour_reset).total_seconds()
        if time_since_hour_reset >= 3600:  # 1 giờ = 3600 giây
            self.hour_request_count = 0
            self.last_hour_reset = now

        # Kiểm tra giới hạn giờ (3000 requests/giờ)
        if self.hour_request_count >= 2800:  # Buffer 200 requests
            wait_time = 3600 - time_since_hour_reset
            logger.warning(f"Đạt giới hạn giờ, đợi {wait_time:.0f} giây...")
            time.sleep(wait_time)
            self.hour_request_count = 0
            self.last_hour_reset = datetime.now()

        # Kiểm tra giới hạn phút (60 requests/phút)
        elif self.minute_request_count >= self.max_requests_per_minute - 2:  # Buffer 2 requests
            wait_time = 60 - time_since_minute_reset
            logger.warning(f"Đạt giới hạn phút, đợi {wait_time:.1f} giây...")
            time.sleep(wait_time)
            self.minute_request_count = 0
            self.last_minute_reset = datetime.now()

        # Đợi để tránh rate limit
        time.sleep(self.rate_limit_delay)

        # Tăng counters
        self.minute_request_count += 1
        self.hour_request_count += 1

        # Log progress
        if self.minute_request_count % 30 == 0:
            logger.info(f"Đã gửi {self.minute_request_count} requests/phút, {self.hour_request_count} requests/giờ")

    def update_events(self, symbol: str) -> int:
        """
        Cập nhật thông tin sự kiện

        Args:
            symbol: Mã cổ phiếu

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật sự kiện cho {symbol}...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            company = Company(symbol=symbol, source='vci')
            df = company.events()

            if df.empty:
                logger.warning(f"Không có dữ liệu sự kiện cho {symbol}")
                return 0

            self.conn.execute("DELETE FROM events WHERE symbol = ?", (symbol,))

            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO events
                    (id, symbol, event_title, en_event_title, public_date, issue_date,
                     source_url, event_list_code, ratio, value, record_date, exright_date,
                     event_list_name, en_event_list_name, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row.get('id', ''), symbol, row.get('event_title', ''),
                    row.get('en__event_title', ''), row.get('public_date', ''),
                    row.get('issue_date', ''), row.get('source_url', ''),
                    row.get('event_list_code', ''), row.get('ratio', 0),
                    row.get('value', 0), row.get('record_date', ''),
                    row.get('exright_date', ''), row.get('event_list_name', ''),
                    row.get('en__event_list_name', '')
                ))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi sự kiện cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật sự kiện cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_news(self, symbol: str) -> int:
        """
        Cập nhật thông tin tin tức

        Args:
            symbol: Mã cổ phiếu

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật tin tức cho {symbol}...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            company = Company(symbol=symbol, source='vci')
            df = company.news()

            if df.empty:
                logger.warning(f"Không có dữ liệu tin tức cho {symbol}")
                return 0

            self.conn.execute("DELETE FROM news WHERE symbol = ?", (symbol,))

            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO news
                    (id, symbol, news_title, news_sub_title, friendly_sub_title,
                     news_image_url, news_source_link, public_date, news_id,
                     news_short_content, news_full_content, close_price, ref_price,
                     floor, ceiling, price_change_pct, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row.get('id', ''), symbol, row.get('news_title', ''),
                    row.get('news_sub_title', ''), row.get('friendly_sub_title', ''),
                    row.get('news_image_url', ''), row.get('news_source_link', ''),
                    row.get('public_date', ''), row.get('news_id', ''),
                    row.get('news_short_content', ''), row.get('news_full_content', ''),
                    row.get('close_price', 0), row.get('ref_price', 0),
                    row.get('floor', 0), row.get('ceiling', 0),
                    row.get('price_change_pct', 0)
                ))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi tin tức cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật tin tức cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_all_for_symbol(self, symbol: str) -> Dict[str, int]:
        """
        Cập nhật tất cả events & news cho một mã cổ phiếu

        Args:
            symbol: Mã cổ phiếu

        Returns:
            Dict[str, int]: Số bản ghi đã cập nhật cho từng loại
        """
        results = {}

        try:
            logger.info(f"Bắt đầu cập nhật events & news cho {symbol}...")

            # Cập nhật từng loại
            results['events'] = self.update_events(symbol)
            results['news'] = self.update_news(symbol)

            total_records = sum(results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi events & news cho {symbol}")

            return results

        except Exception as e:
            logger.error(f"Lỗi cập nhật events & news cho {symbol}: {e}")
            return results

    def update_multiple_symbols(self, symbols: List[str]) -> Dict[str, Dict[str, int]]:
        """
        Cập nhật events & news cho nhiều mã cổ phiếu

        Args:
            symbols: Danh sách mã cổ phiếu

        Returns:
            Dict[str, Dict[str, int]]: Kết quả cập nhật cho từng mã
        """
        all_results = {}

        for symbol in symbols:
            try:
                all_results[symbol] = self.update_all_for_symbol(symbol)
            except Exception as e:
                logger.error(f"Lỗi cập nhật events & news cho {symbol}: {e}")
                all_results[symbol] = {}

        return all_results

    def update_all_listed_stocks(self) -> Dict[str, int]:
        """
        Cập nhật events & news cho tất cả cổ phiếu đang niêm yết

        Returns:
            Dict[str, int]: Tổng số bản ghi đã cập nhật cho từng loại
        """
        try:
            logger.info("Bắt đầu cập nhật events & news cho tất cả cổ phiếu đang niêm yết...")

            # Lấy danh sách cổ phiếu đang niêm yết
            # Note: Database chỉ chứa listed stocks (delisted đã bị bỏ qua)
            stocks_df = pd.read_sql_query(
                "SELECT ticker FROM stocks",
                self.conn
            )

            if stocks_df.empty:
                logger.warning("Không có cổ phiếu đang niêm yết nào")
                return {}

            symbols = stocks_df['ticker'].tolist()
            logger.info(f"Tìm thấy {len(symbols)} cổ phiếu đang niêm yết")

            # Cập nhật cho từng cổ phiếu
            all_results = {}
            total_results = {
                'events': 0,
                'news': 0
            }

            for i, symbol in enumerate(symbols):
                try:
                    logger.info(f"Đang cập nhật {i+1}/{len(symbols)}: {symbol}")
                    results = self.update_all_for_symbol(symbol)

                    for key, count in results.items():
                        total_results[key] += count

                    all_results[symbol] = results

                except Exception as e:
                    logger.error(f"Lỗi cập nhật events & news cho {symbol}: {e}")
                    all_results[symbol] = {}

            total_records = sum(total_results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi events & news cho {len(symbols)} cổ phiếu")

            return total_results

        except Exception as e:
            logger.error(f"Lỗi cập nhật events & news cho tất cả cổ phiếu: {e}")
            return {}

    def update_recent_symbols(self, days: int = 7) -> Dict[str, int]:
        """
        Cập nhật events & news cho các cổ phiếu có activity gần đây
        (ưu tiên các cổ phiếu có events/news trong N ngày qua)

        Args:
            days: Số ngày cần xem xét

        Returns:
            Dict[str, int]: Tổng số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật events & news cho các symbol hoạt động trong {days} ngày qua...")

            # Lấy danh sách symbol có events hoặc news gần đây
            symbols_df = pd.read_sql_query(f'''
                SELECT DISTINCT symbol FROM events
                WHERE public_date >= date('now', '-{days} days')
                UNION
                SELECT DISTINCT symbol FROM news
                WHERE public_date >= strftime('%s', date('now', '-{days} days'))
            ''', self.conn)

            if symbols_df.empty:
                logger.info("Không có symbol nào có activity gần đây, cập nhật tất cả...")
                return self.update_all_listed_stocks()

            symbols = symbols_df['symbol'].tolist()
            logger.info(f"Tìm thấy {len(symbols)} symbol có activity gần đây")

            total_results = {
                'events': 0,
                'news': 0
            }

            for symbol in symbols:
                try:
                    results = self.update_all_for_symbol(symbol)
                    for key, count in results.items():
                        total_results[key] += count
                except Exception as e:
                    logger.error(f"Lỗi cập nhật {symbol}: {e}")

            total_records = sum(total_results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi events & news")

            return total_results

        except Exception as e:
            logger.error(f"Lỗi cập nhật events & news gần đây: {e}")
            return {}


# ============================================================================
# CLI INTERFACE - Chạy trực tiếp file này mà không cần import
# ============================================================================
def main():
    """
    CLI interface để chạy file độc lập
    Ví dụ: python3 -m stock_database.events_news_updater
    hoặc: cd stock_database && python3 events_news_updater.py
    """
    # Import StockDatabase với xử lý đường dẫn
    import sys
    from pathlib import Path

    # Thêm thư mục cha vào sys.path nếu cần
    current_dir = Path(__file__).parent
    parent_dir = current_dir.parent
    if str(parent_dir) not in sys.path:
        sys.path.insert(0, str(parent_dir))

    from stock_database import StockDatabase
    from stock_database.paths import default_db_path

    print("🚀 Bắt đầu cập nhật Events & News (Realtime data)...")

    with StockDatabase(str(default_db_path())) as db:
        # Tạo events_news_updater instance (chỉ có logic, không có trong StockDatabase class)
        updater = EventsNewsUpdater(db.conn)

        print("📰 Đang tải Events & News từ VNSTOCK API...")

        # Lựa chọn cập nhật dữ liệu
        print("\n=== LỰA CHỌN LOẠI THÔNG TIN ===")
        print("1. Tất cả (Events + News)")
        print("2. Chỉ Events")
        print("3. Chỉ News")

        info_choice = input("\nNhập lựa chọn (1-3): ").strip()

        print("\n=== LỰA CHỌN PHẠM VI ===")
        print("1. Tất cả cổ phiếu đang niêm yết")
        print("2. Cổ phiếu có activity trong 7 ngày qua (recommended cho daily update)")
        print("3. Một cổ phiếu cụ thể")
        print("4. Danh sách cổ phiếu (cách nhau bằng dấu phẩy)")
        print("5. Cổ phiếu theo sàn (HOSE/HNX/UPCOM)")
        print("6. Cổ phiếu theo chỉ số (VN30/VN100/HNX30)")

        scope_choice = input("\nNhập lựa chọn (1-6): ").strip()

        results = {}
        symbols = []

        # Xử lý lựa chọn phạm vi
        if scope_choice == '1':
            print("\n🔄 Đang lấy danh sách tất cả cổ phiếu đang niêm yết...")
            stocks_df = db.get_listed_stocks()
            if stocks_df.empty:
                print("❌ Không có cổ phiếu nào đang niêm yết!")
                return
            symbols = stocks_df['ticker'].tolist()
            print(f"📋 Tìm thấy {len(symbols)} cổ phiếu đang niêm yết")

        elif scope_choice == '2':
            print("\n🔄 Đang lấy danh sách cổ phiếu có activity gần đây...")
            # Lấy symbols có activity gần đây
            symbols_df = pd.read_sql_query('''
                SELECT DISTINCT symbol FROM events
                WHERE public_date >= date('now', '-7 days')
                UNION
                SELECT DISTINCT symbol FROM news
                WHERE public_date >= strftime('%s', date('now', '-7 days'))
            ''', db.conn)
            if symbols_df.empty:
                print("⚠️  Không có activity gần đây, sẽ cập nhật tất cả...")
                stocks_df = db.get_listed_stocks()
                symbols = stocks_df['ticker'].tolist()
            else:
                symbols = symbols_df['symbol'].tolist()
            print(f"📋 Tìm thấy {len(symbols)} symbol có activity gần đây")

        elif scope_choice == '3':
            symbol = input("Nhập mã cổ phiếu: ").strip().upper()
            symbols = [symbol]

        elif scope_choice == '4':
            symbols_input = input("Nhập danh sách mã cổ phiếu (cách nhau bằng dấu phẩy): ").strip().upper()
            symbols = [s.strip() for s in symbols_input.split(',') if s.strip()]

        elif scope_choice == '5':
            exchange = input("Nhập mã sàn (HOSE/HNX/UPCOM): ").strip().upper()
            stocks_df = db.get_stocks_by_exchange(exchange)
            if stocks_df.empty:
                print(f"❌ Không có cổ phiếu nào trên sàn {exchange}!")
                return
            symbols = stocks_df['ticker'].tolist()
            print(f"📋 Tìm thấy {len(symbols)} cổ phiếu trên sàn {exchange}")

        elif scope_choice == '6':
            index_code = input("Nhập mã chỉ số (VN30/VN100/HNX30): ").strip().upper()
            stocks_df = db.get_stocks_by_index(index_code)
            if stocks_df.empty:
                print(f"❌ Không có cổ phiếu nào trong chỉ số {index_code}!")
                return
            symbols = stocks_df['ticker'].tolist()
            print(f"📋 Tìm thấy {len(symbols)} cổ phiếu trong chỉ số {index_code}")

        else:
            print("❌ Lựa chọn phạm vi không hợp lệ!")
            return

        if not symbols:
            print("❌ Không có cổ phiếu nào để cập nhật!")
            return

        print(f"\n🔄 Bắt đầu cập nhật events & news cho {len(symbols)} cổ phiếu...")

        # Xử lý lựa chọn loại thông tin
        if info_choice == '1':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật events & news cho {symbol}...")
                try:
                    result = updater.update_all_for_symbol(symbol)
                    results[symbol] = result
                    total = sum(result.values())
                    print(f"✅ {symbol}: {total} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {}

        elif info_choice == '2':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật events cho {symbol}...")
                try:
                    count = updater.update_events(symbol)
                    results[symbol] = {'events': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'events': 0}

        elif info_choice == '3':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật news cho {symbol}...")
                try:
                    count = updater.update_news(symbol)
                    results[symbol] = {'news': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'news': 0}

        else:
            print("❌ Lựa chọn thông tin không hợp lệ!")
            return

        # Hiển thị kết quả
        print("\n✅ Hoàn thành!")
        print("\n📈 Kết quả:")

        # Tổng hợp kết quả
        total_by_type = {}
        successful_symbols = 0

        for symbol, result in results.items():
            if result and sum(result.values()) > 0:
                successful_symbols += 1
                for info_type, count in result.items():
                    if info_type not in total_by_type:
                        total_by_type[info_type] = 0
                    total_by_type[info_type] += count

        print(f"  - Số cổ phiếu cập nhật thành công: {successful_symbols}/{len(symbols)}")

        for info_type, total in total_by_type.items():
            type_name = {
                'events': 'Sự kiện',
                'news': 'Tin tức'
            }.get(info_type, info_type)
            print(f"  - {type_name}: {total:,} bản ghi")

        print("\n🎉 Database Events & News đã sẵn sàng sử dụng!")
        print("\n💡 Tips:")
        print("  - Chạy mode '2. Cổ phiếu có activity trong 7 ngày qua' mỗi ngày để cập nhật nhanh")
        print("  - Chạy mode '1. Tất cả cổ phiếu' hàng tuần để đảm bảo không bỏ sót")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy thao tác bởi người dùng")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        print("\n💡 Gợi ý:")
        print("1. Đảm bảo đã cài đặt thư viện: pip install vnstock")
        print("2. Kiểm tra kết nối internet")
        print("3. Thử lại sau vài phút nếu API bị lỗi")
