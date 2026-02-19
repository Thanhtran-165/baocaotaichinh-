"""
Module cập nhật thông tin doanh nghiệp (Static data) từ VNSTOCK API vào database
- Static data: Overview, Shareholders, Officers, Subsidiaries
- Realtime data (Events, News): Xem events_news_updater.py
"""

import pandas as pd
import logging
import time
from typing import List, Dict, Optional
from datetime import datetime
try:
    from vnstock import Company
except ImportError:
    print("Cần cài đặt vnstock: pip install vnstock")
    Company = None

logger = logging.getLogger(__name__)

class CompanyInfoUpdater:
    """
    Class chịu trách nhiệm cập nhật thông tin doanh nghiệp (Static data) từ VNSTOCK API
    Static data: Thông tin ít thay đổi (cập nhật theo tháng/quý)
    - Overview: Thông tin tổng quan
    - Shareholders: Cổ đông lớn
    - Officers: Ban lãnh đạo
    - Subsidiaries: Công ty con

    Realtime data (Events, News): Xem EventsNewsUpdater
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
    
    def update_company_overview(self, symbol: str) -> int:
        """
        Cập nhật thông tin tổng quan công ty
        
        Args:
            symbol: Mã cổ phiếu
            
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật thông tin tổng quan cho {symbol}...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            # Lấy dữ liệu từ API
            company = Company(symbol=symbol, source='vci')
            df = company.overview()
            
            if df.empty:
                logger.warning(f"Không có dữ liệu thông tin tổng quan cho {symbol}")
                return 0
            
            # Xóa dữ liệu cũ và chèn mới
            self.conn.execute("DELETE FROM company_overview WHERE symbol = ?", (symbol,))
            
            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO company_overview 
                    (symbol, id, issue_share, history, company_profile, 
                     icb_name3, icb_name2, icb_name4, 
                     financial_ratio_issue_share, charter_capital, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row['symbol'], row.get('id', ''), row.get('issue_share', 0),
                    row.get('history', ''), row.get('company_profile', ''),
                    row.get('icb_name3', ''), row.get('icb_name2', ''),
                    row.get('icb_name4', ''), row.get('financial_ratio_issue_share', 0),
                    row.get('charter_capital', 0)
                ))
                count += 1
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi thông tin tổng quan cho {symbol}")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật thông tin tổng quan cho {symbol}: {e}")
            self.conn.rollback()
            return 0
    
    def update_shareholders(self, symbol: str) -> int:
        """
        Cập nhật thông tin cổ đông lớn
        
        Args:
            symbol: Mã cổ phiếu
            
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật cổ đông lớn cho {symbol}...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            company = Company(symbol=symbol, source='vci')
            df = company.shareholders()
            
            if df.empty:
                logger.warning(f"Không có dữ liệu cổ đông lớn cho {symbol}")
                return 0
            
            self.conn.execute("DELETE FROM shareholders WHERE symbol = ?", (symbol,))
            
            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO shareholders 
                    (id, symbol, share_holder, quantity, share_own_percent, update_date, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row.get('id', ''), symbol, row.get('share_holder', ''),
                    row.get('quantity', 0), row.get('share_own_percent', 0),
                    row.get('update_date', '')
                ))
                count += 1
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi cổ đông lớn cho {symbol}")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật cổ đông lớn cho {symbol}: {e}")
            self.conn.rollback()
            return 0
    
    def update_officers(self, symbol: str, filter_by: str = 'working') -> int:
        """
        Cập nhật thông tin ban lãnh đạo
        
        Args:
            symbol: Mã cổ phiếu
            filter_by: Lọc theo trạng thái (working/resigned/all)
            
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật ban lãnh đạo cho {symbol} (filter: {filter_by})...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            company = Company(symbol=symbol, source='vci')
            df = company.officers(filter_by=filter_by)
            
            if df.empty:
                logger.warning(f"Không có dữ liệu ban lãnh đạo cho {symbol}")
                return 0
            
            self.conn.execute("DELETE FROM officers WHERE symbol = ?", (symbol,))
            
            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO officers 
                    (id, symbol, officer_name, officer_position, position_short_name,
                     update_date, officer_own_percent, quantity, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row.get('id', ''), symbol, row.get('officer_name', ''),
                    row.get('officer_position', ''), row.get('position_short_name', ''),
                    row.get('update_date', ''), row.get('officer_own_percent', 0),
                    row.get('quantity', 0), filter_by
                ))
                count += 1
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi ban lãnh đạo cho {symbol}")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật ban lãnh đạo cho {symbol}: {e}")
            self.conn.rollback()
            return 0
    
    def update_subsidiaries(self, symbol: str, filter_by: str = 'all') -> int:
        """
        Cập nhật thông tin công ty con
        
        Args:
            symbol: Mã cổ phiếu
            filter_by: Lọc theo loại (all/subsidiary)
            
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật công ty con cho {symbol} (filter: {filter_by})...")

            # Check rate limit trước khi gọi API
            self._check_rate_limit()

            company = Company(symbol=symbol, source='vci')
            df = company.subsidiaries(filter_by=filter_by)
            
            if df.empty:
                logger.warning(f"Không có dữ liệu công ty con cho {symbol}")
                return 0
            
            self.conn.execute("DELETE FROM subsidiaries WHERE symbol = ?", (symbol,))
            
            count = 0
            for _, row in df.iterrows():
                self.conn.execute('''
                    INSERT OR REPLACE INTO subsidiaries 
                    (id, symbol, sub_organ_code, ownership_percent, organ_name, type, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (
                    row.get('id', ''), symbol, row.get('sub_organ_code', ''),
                    row.get('ownership_percent', 0), row.get('organ_name', ''),
                    row.get('type', '')
                ))
                count += 1
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi công ty con cho {symbol}")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật công ty con cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_all_company_info(self, symbol: str) -> Dict[str, int]:
        """
        Cập nhật tất cả thông tin doanh nghiệp cho một mã cổ phiếu

        Args:
            symbol: Mã cổ phiếu

        Returns:
            Dict[str, int]: Số bản ghi đã cập nhật cho từng loại thông tin
        """
        results = {}

        try:
            logger.info(f"Bắt đầu cập nhật tất cả thông tin doanh nghiệp cho {symbol}...")

            # Cập nhật từng loại thông tin
            results['overview'] = self.update_company_overview(symbol)
            results['shareholders'] = self.update_shareholders(symbol)
            results['officers'] = self.update_officers(symbol)
            results['subsidiaries'] = self.update_subsidiaries(symbol)

            total_records = sum(results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi thông tin doanh nghiệp cho {symbol}")

            return results

        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả thông tin doanh nghiệp cho {symbol}: {e}")
            return results
    
    def update_multiple_companies(self, symbols: List[str]) -> Dict[str, Dict[str, int]]:
        """
        Cập nhật thông tin doanh nghiệp cho nhiều mã cổ phiếu
        
        Args:
            symbols: Danh sách mã cổ phiếu
            
        Returns:
            Dict[str, Dict[str, int]]: Kết quả cập nhật cho từng mã
        """
        all_results = {}
        
        for symbol in symbols:
            try:
                all_results[symbol] = self.update_all_company_info(symbol)
            except Exception as e:
                logger.error(f"Lỗi cập nhật thông tin cho {symbol}: {e}")
                all_results[symbol] = {}
        
        return all_results
    
    def update_all_listed_companies(self) -> Dict[str, int]:
        """
        Cập nhật thông tin doanh nghiệp cho tất cả cổ phiếu đang niêm yết
        
        Returns:
            Dict[str, int]: Tổng số bản ghi đã cập nhật cho từng loại thông tin
        """
        try:
            logger.info("Bắt đầu cập nhật thông tin doanh nghiệp cho tất cả cổ phiếu đang niêm yết...")
            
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
            
            # Cập nhật thông tin cho từng cổ phiếu
            all_results = {}
            total_results = {
                'overview': 0,
                'shareholders': 0,
                'officers': 0,
                'subsidiaries': 0
            }
            
            for i, symbol in enumerate(symbols):
                try:
                    logger.info(f"Đang cập nhật {i+1}/{len(symbols)}: {symbol}")
                    results = self.update_all_company_info(symbol)
                    
                    for key, count in results.items():
                        total_results[key] += count
                    
                    all_results[symbol] = results
                    
                except Exception as e:
                    logger.error(f"Lỗi cập nhật thông tin cho {symbol}: {e}")
                    all_results[symbol] = {}
            
            total_records = sum(total_results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi thông tin doanh nghiệp cho {len(symbols)} cổ phiếu")
            
            return total_results
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật thông tin doanh nghiệp cho tất cả cổ phiếu: {e}")
            return {}


# ============================================================================
# CLI INTERFACE - Chạy trực tiếp file này mà không cần import
# ============================================================================
def main():
    """
    CLI interface để chạy file độc lập
    Ví dụ: python3 -m stock_database.company_info_updater
    hoặc: cd stock_database && python3 company_info_updater.py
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

    print("🚀 Bắt đầu tải thông tin doanh nghiệp...")

    with StockDatabase(str(default_db_path())) as db:
        updater = db.company_updater

        print("📊 Đang tải thông tin doanh nghiệp từ VNSTOCK API...")

        # Lựa chọn cập nhật dữ liệu
        print("\n=== LỰA CHỌN LOẠI THÔNG TIN ===")
        print("1. Tất cả thông tin")
        print("2. Chỉ thông tin tổng quan")
        print("3. Chỉ thông tin cổ đông lớn")
        print("4. Chỉ thông tin ban lãnh đạo")
        print("5. Chỉ thông tin công ty con")

        info_choice = input("\nNhập lựa chọn (1-5): ").strip()

        print("\n=== LỰA CHỌN PHẠM VI ===")
        print("1. Tất cả cổ phiếu đang niêm yết")
        print("2. Một cổ phiếu cụ thể")
        print("3. Danh sách cổ phiếu (cách nhau bằng dấu phẩy)")
        print("4. Cổ phiếu theo sàn (HOSE/HNX/UPCOM)")
        print("5. Cổ phiếu theo chỉ số (VN30/VN100/HNX30)")

        scope_choice = input("\nNhập lựa chọn (1-5): ").strip()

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
            symbol = input("Nhập mã cổ phiếu: ").strip().upper()
            symbols = [symbol]

        elif scope_choice == '3':
            symbols_input = input("Nhập danh sách mã cổ phiếu (cách nhau bằng dấu phẩy): ").strip().upper()
            symbols = [s.strip() for s in symbols_input.split(',') if s.strip()]

        elif scope_choice == '4':
            exchange = input("Nhập mã sàn (HOSE/HNX/UPCOM): ").strip().upper()
            stocks_df = db.get_stocks_by_exchange(exchange)
            if stocks_df.empty:
                print(f"❌ Không có cổ phiếu nào trên sàn {exchange}!")
                return
            symbols = stocks_df['ticker'].tolist()
            print(f"📋 Tìm thấy {len(symbols)} cổ phiếu trên sàn {exchange}")

        elif scope_choice == '5':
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

        print(f"\n🔄 Bắt đầu cập nhật thông tin cho {len(symbols)} cổ phiếu...")

        # Xử lý lựa chọn loại thông tin
        if info_choice == '1':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật tất cả thông tin cho {symbol}...")
                try:
                    result = updater.update_all_company_info(symbol)
                    results[symbol] = result
                    total = sum(result.values())
                    print(f"✅ {symbol}: {total} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {}

        elif info_choice == '2':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật thông tin tổng quan cho {symbol}...")
                try:
                    count = updater.update_company_overview(symbol)
                    results[symbol] = {'overview': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'overview': 0}

        elif info_choice == '3':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật cổ đông lớn cho {symbol}...")
                try:
                    count = updater.update_shareholders(symbol)
                    results[symbol] = {'shareholders': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'shareholders': 0}

        elif info_choice == '4':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật ban lãnh đạo cho {symbol}...")
                try:
                    count = updater.update_officers(symbol)
                    results[symbol] = {'officers': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'officers': 0}

        elif info_choice == '5':
            for i, symbol in enumerate(symbols):
                print(f"\n📊 [{i+1}/{len(symbols)}] Đang cập nhật công ty con cho {symbol}...")
                try:
                    count = updater.update_subsidiaries(symbol)
                    results[symbol] = {'subsidiaries': count}
                    print(f"✅ {symbol}: {count} bản ghi")
                except Exception as e:
                    print(f"❌ Lỗi cập nhật {symbol}: {e}")
                    results[symbol] = {'subsidiaries': 0}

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
                'overview': 'Thông tin tổng quan',
                'shareholders': 'Cổ đông lớn',
                'officers': 'Ban lãnh đạo',
                'subsidiaries': 'Công ty con'
            }.get(info_type, info_type)
            print(f"  - {type_name}: {total:,} bản ghi")

        print("\n🎉 Database thông tin doanh nghiệp đã sẵn sàng sử dụng!")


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
