"""
Module cập nhật dữ liệu giá lịch sử từ VNDirect API
"""

import pandas as pd
import logging
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
try:
    from vnstock import Quote
except ImportError:
    print("Cần cài đặt vnstock: pip install vnstock")
    Quote = None

logger = logging.getLogger(__name__)

class PriceHistoryUpdater:
    """
    Class chịu trách nhiệm cập nhật dữ liệu giá lịch sử từ VNDirect API
    """
    
    def __init__(self, db_connection):
        """
        Khởi tạo updater
        
        Args:
            db_connection: Kết nối database SQLite
        """
        self.conn = db_connection
        self.rate_limit_delay = 1.0  # Giây giữa các requests (60 requests/phút = 1 giây mỗi request)
        self.hourly_request_count = 0
        self.hourly_limit = 3000  # Giới hạn 3000 requests/giờ
        self.last_hour_reset = datetime.now()
        
        if not Quote:
            raise ImportError("Không thể import vnstock. Vui lòng cài đặt: pip install vnstock")
    
    def _check_rate_limit(self):
        """Kiểm tra và xử lý rate limit"""
        now = datetime.now()
        
        # Reset counter mỗi giờ
        if (now - self.last_hour_reset).seconds >= 3600:
            self.hourly_request_count = 0
            self.last_hour_reset = now
        
        # Kiểm tra giới hạn giờ
        if self.hourly_request_count >= self.hourly_limit:
            wait_time = 3600 - (now - self.last_hour_reset).seconds
            logger.warning(f"Đạt giới hạn requests/giờ. Chờ {wait_time} giây...")
            time.sleep(wait_time)
            self.hourly_request_count = 0
            self.last_hour_reset = datetime.now()
        
        # Delay giữa các requests
        time.sleep(self.rate_limit_delay)
        self.hourly_request_count += 1
    
    def _get_price_data(self, symbol: str, start_date: str = '2000-01-01', 
                       end_date: str = None, interval: str = '1D') -> pd.DataFrame:
        """
        Lấy dữ liệu giá cho một symbol
        
        Args:
            symbol: Mã cổ phiếu hoặc chỉ số
            start_date: Ngày bắt đầu (YYYY-MM-DD)
            end_date: Ngày kết thúc (YYYY-MM-DD)
            interval: Khung thời gian ('1D', '1W', '1M', v.v.)
            
        Returns:
            pd.DataFrame: Dữ liệu giá
        """
        try:
            self._check_rate_limit()
            
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')
            
            logger.info(f"Đang tải dữ liệu cho {symbol} từ {start_date} đến {end_date}")
            
            quote = Quote(symbol=symbol, source='vnd')
            df = quote.history(start=start_date, end=end_date, interval=interval)
            
            if df.empty:
                logger.warning(f"Không có dữ liệu cho {symbol}")
                return pd.DataFrame()
            
            # Chuẩn hóa dữ liệu
            df['symbol'] = symbol
            df = df.rename(columns={
                'time': 'time',
                'close': 'close',
                'open': 'open',
                'high': 'high',
                'low': 'low',
                'volume': 'volume'
            })
            
            # Chuyển đổi timestamp thành chuỗi định dạng YYYY-MM-DD để tương thích với SQLite
            df['time'] = pd.to_datetime(df['time']).dt.strftime('%Y-%m-%d')
            
            return df[['symbol', 'time', 'open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            logger.error(f"Lỗi lấy dữ liệu cho {symbol}: {e}")
            return pd.DataFrame()
    
    def update_symbol_price_history(self, symbol: str, start_date: str = '2000-01-01', 
                                end_date: str = None) -> int:
        """
        Cập nhật dữ liệu giá lịch sử cho một symbol
        
        Args:
            symbol: Mã cổ phiếu hoặc chỉ số
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            # Lấy dữ liệu từ API
            df = self._get_price_data(symbol, start_date, end_date)
            
            if df.empty:
                return 0
            
            # Xóa dữ liệu cũ cho symbol này trong khoảng thời gian
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')
            
            self.conn.execute('''
                DELETE FROM stock_price_history 
                WHERE symbol = ? AND time BETWEEN ? AND ?
            ''', (symbol, start_date, end_date))
            
            # Chèn dữ liệu mới
            count = 0
            for _, row in df.iterrows():
                try:
                    self.conn.execute('''
                        INSERT OR REPLACE INTO stock_price_history 
                        (symbol, time, open, high, low, close, volume)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        row['symbol'], row['time'], row['open'], 
                        row['high'], row['low'], row['close'], row['volume']
                    ))
                    count += 1
                except Exception as e:
                    logger.warning(f"Lỗi chèn bản ghi {symbol} {row.get('time', 'unknown')}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi cho {symbol}")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật dữ liệu cho {symbol}: {e}")
            self.conn.rollback()
            return 0
    
    def update_all_stocks_price_history(self, start_date: str = '2000-01-01', 
                                    end_date: str = None) -> Dict[str, int]:
        """
        Cập nhật dữ liệu giá lịch sử cho tất cả cổ phiếu đang niêm yết
        
        Args:
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            Dict[str, int]: Số bản ghi đã cập nhật cho từng cổ phiếu
        """
        results = {}
        
        try:
            # Lấy danh sách cổ phiếu đang niêm yết
            # Note: Database chỉ chứa listed stocks (delisted đã bị bỏ qua)
            stocks_df = pd.read_sql_query('''
                SELECT DISTINCT ticker as symbol
                FROM stocks
                ORDER BY ticker
            ''', self.conn)
            
            if stocks_df.empty:
                logger.warning("Không có cổ phiếu nào đang niêm yết")
                return results
            
            total_symbols = len(stocks_df)
            logger.info(f"Bắt đầu cập nhật dữ liệu giá cho {total_symbols} cổ phiếu")
            
            for idx, row in stocks_df.iterrows():
                symbol = row['symbol']
                logger.info(f"Tiến độ: {idx + 1}/{total_symbols} - {symbol}")
                
                count = self.update_symbol_price_history(symbol, start_date, end_date)
                results[symbol] = count
                
                # Hiển thị tiến độ
                if (idx + 1) % 10 == 0:
                    logger.info(f"Đã hoàn thành {idx + 1}/{total_symbols} cổ phiếu")
            
            logger.info(f"Hoàn thành cập nhật dữ liệu giá cho {total_symbols} cổ phiếu")
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật dữ liệu tất cả cổ phiếu: {e}")
        
        return results
    
    def update_indices_price_history(self, start_date: str = '2000-01-01', 
                                 end_date: str = None) -> Dict[str, int]:
        """
        Cập nhật dữ liệu giá lịch sử cho các chỉ số chính
        
        Args:
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            Dict[str, int]: Số bản ghi đã cập nhật cho từng chỉ số
        """
        results = {}
        
        # Danh sách các chỉ số chính
        main_indices = [
            'VNINDEX', 'HNXINDEX', 'UPCOMINDEX',
            'VN30', 'VN100', 'HNX30', 
            'VNSML', 'VNMID', 'VNALL',
            'VNREAL', 'VNMAT', 'VNIT', 'VNHEAL',
            'VNFINSELECT', 'VNFIN', 'VNENE', 'VNDIAMOND',
            'VNCONS', 'VNCOND'
        ]
        
        try:
            logger.info(f"Bắt đầu cập nhật dữ liệu giá cho {len(main_indices)} chỉ số")
            
            for idx, symbol in enumerate(main_indices):
                logger.info(f"Tiến độ: {idx + 1}/{len(main_indices)} - {symbol}")
                
                count = self.update_symbol_price_history(symbol, start_date, end_date)
                results[symbol] = count
            
            logger.info(f"Hoàn thành cập nhật dữ liệu giá cho các chỉ số")
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật dữ liệu chỉ số: {e}")
        
        return results
    
    def update_all_price_history(self, start_date: str = '2000-01-01', 
                              end_date: str = None) -> Dict[str, int]:
        """
        Cập nhật dữ liệu giá lịch sử cho cả cổ phiếu và chỉ số
        
        Args:
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            Dict[str, int]: Tổng hợp kết quả cập nhật
        """
        results = {}
        
        try:
            logger.info("Bắt đầu cập nhật toàn bộ dữ liệu giá lịch sử...")
            
            # Cập nhật cổ phiếu
            logger.info("=== CẬP NHẬT DỮ LIỆU CỔ PHIẾU ===")
            stock_results = self.update_all_stocks_price_history(start_date, end_date)
            results['stocks'] = stock_results
            
            # Cập nhật chỉ số
            logger.info("=== CẬP NHẬT DỮ LIỆU CHỈ SỐ ===")
            index_results = self.update_indices_price_history(start_date, end_date)
            results['indices'] = index_results
            
            # Thống kê tổng hợp
            total_stock_records = sum(stock_results.values())
            total_index_records = sum(index_results.values())
            
            logger.info(f"=== KẾT QUẢ ===")
            logger.info(f"Cổ phiếu: {len(stock_results)} symbols, {total_stock_records} bản ghi")
            logger.info(f"Chỉ số: {len(index_results)} symbols, {total_index_records} bản ghi")
            logger.info(f"Tổng cộng: {total_stock_records + total_index_records} bản ghi")
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật toàn bộ dữ liệu giá: {e}")
        
        return results
    
    def get_price_history(self, symbol: str, start_date: str = None, 
                        end_date: str = None) -> pd.DataFrame:
        """
        Lấy dữ liệu giá lịch sử từ database
        
        Args:
            symbol: Mã cổ phiếu hoặc chỉ số
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            
        Returns:
            pd.DataFrame: Dữ liệu giá
        """
        try:
            query = '''
                SELECT symbol, time, open, high, low, close, volume
                FROM stock_price_history
                WHERE symbol = ?
            '''
            params = [symbol]
            
            if start_date:
                query += ' AND time >= ?'
                params.append(start_date)
            
            if end_date:
                query += ' AND time <= ?'
                params.append(end_date)
            
            query += ' ORDER BY time'
            
            return pd.read_sql_query(query, self.conn, params=params)
            
        except Exception as e:
            logger.error(f"Lỗi lấy dữ liệu giá cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_price_statistics(self) -> Dict:
        """
        Lấy thống kê về dữ liệu giá
        
        Returns:
            Dict: Thống kê dữ liệu giá
        """
        try:
            stats = {}
            
            # Tổng số bản ghi
            result = self.conn.execute("SELECT COUNT(*) as count FROM stock_price_history").fetchone()
            stats['total_records'] = result['count'] if result else 0
            
            # Số symbol có dữ liệu
            result = self.conn.execute("SELECT COUNT(DISTINCT symbol) as count FROM stock_price_history").fetchone()
            stats['total_symbols'] = result['count'] if result else 0
            
            # Khoảng thời gian dữ liệu
            result = self.conn.execute('''
                SELECT MIN(time) as min_date, MAX(time) as max_date 
                FROM stock_price_history
            ''').fetchone()
            
            if result:
                stats['date_range'] = {
                    'start': result['min_date'],
                    'end': result['max_date']
                }
            
            # Số bản ghi theo symbol
            df = pd.read_sql_query('''
                SELECT symbol, COUNT(*) as count 
                FROM stock_price_history 
                GROUP BY symbol 
                ORDER BY count DESC
            ''', self.conn)
            
            if not df.empty:
                stats['by_symbol'] = df.set_index('symbol')['count'].to_dict()
                stats['top_symbols'] = df.head(10).to_dict('records')
            
            return stats
            
        except Exception as e:
            logger.error(f"Lỗi lấy thống kê dữ liệu giá: {e}")
            return {}


# ============================================================================
# CLI INTERFACE - Chạy trực tiếp file này mà không cần import
# ============================================================================
def main():
    """
    CLI interface để chạy file độc lập
    Ví dụ: python3 -m stock_database.price_history_updater
    hoặc: cd stock_database && python3 price_history_updater.py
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

    print("🚀 Bắt đầu tải dữ liệu giá lịch sử...")

    # Khởi tạo database
    with StockDatabase(str(default_db_path())) as db:

        print("📊 Đang tải dữ liệu giá lịch sử từ VNDIRECT API...")

        # Cập nhật dữ liệu giá lịch sử
        # Bạn có thể thay đổi ngày bắt đầu và kết thúc nếu cần
        start_date = '2000-01-01'  # Bắt đầu từ năm 2000
        end_date = None  # Đến ngày hiện tại

        print(f"⏰ Khoảng thời gian: {start_date} đến {end_date or 'hiện tại'}")

        # Lựa chọn cập nhật dữ liệu
        print("\n=== LỰA CHỌN ===")
        print("1. Cập nhật tất cả (cổ phiếu + chỉ số) - CHỈ LẤY CỔ PHIẾU ĐANG NIÊM YẾT")
        print("2. Chỉ cập nhật cổ phiếu - CHỈ LẤY CỔ PHIẾU ĐANG NIÊM YẾT")
        print("3. Chỉ cập nhật chỉ số")
        print("4. Cập nhật một symbol cụ thể")

        choice = input("\nNhập lựa chọn (1-4): ").strip()

        results = {}

        if choice == '1':
            print("\n🔄 Đang cập nhật tất cả dữ liệu...")
            results = db.update_all_price_history(start_date, end_date)

        elif choice == '2':
            print("\n🔄 Đang cập nhật dữ liệu cổ phiếu...")
            results = db.update_all_stocks_price_history(start_date, end_date)

        elif choice == '3':
            print("\n🔄 Đang cập nhật dữ liệu chỉ số...")
            results = db.update_indices_price_history(start_date, end_date)

        elif choice == '4':
            symbol = input("Nhập mã cổ phiếu/chỉ số: ").strip().upper()
            print(f"\n🔄 Đang cập nhật dữ liệu cho {symbol}...")
            count = db.update_symbol_price_history(symbol, start_date, end_date)
            results = {symbol: count}

        else:
            print("❌ Lựa chọn không hợp lệ!")
            return

        # Hiển thị kết quả
        print("\n✅ Hoàn thành!")
        print("\n📈 Kết quả:")

        if isinstance(results, dict):
            if 'stocks' in results:
                stock_results = results['stocks']
                total_stock_records = sum(stock_results.values())
                print(f"  - Cổ phiếu: {len(stock_results)} symbols, {total_stock_records} bản ghi")

            if 'indices' in results:
                index_results = results['indices']
                total_index_records = sum(index_results.values())
                print(f"  - Chỉ số: {len(index_results)} symbols, {total_index_records} bản ghi")

            if 'price_history' in results:
                price_results = results['price_history']
                total_price_records = sum(price_results.values()) if price_results else 0
                print(f"  - Dữ liệu giá lịch sử: {len(price_results) if price_results else 0} symbols, {total_price_records} bản ghi")

            if 'stocks' not in results and 'indices' not in results and 'price_history' not in results:
                # Kết quả cho một symbol hoặc danh sách symbols
                total_records = sum(results.values())
                print(f"  - Tổng cộng: {len(results)} symbols, {total_records} bản ghi")
        else:
            print(f"  - Đã cập nhật: {results} bản ghi")

        # Hiển thị thống kê database
        print("\n📊 Thống kê database:")
        stats = db.price_updater.get_price_statistics()

        if stats:
            print(f"  - Tổng bản ghi: {stats.get('total_records', 0):,}")
            print(f"  - Tổng symbols: {stats.get('total_symbols', 0)}")

            if 'date_range' in stats:
                date_range = stats['date_range']
                print(f"  - Khoảng thời gian: {date_range.get('start', 'N/A')} đến {date_range.get('end', 'N/A')}")

            # Hiển thị top 10 symbols có nhiều dữ liệu nhất
            if 'top_symbols' in stats:
                print("\n🏆 Top 10 symbols có nhiều dữ liệu nhất:")
                for idx, symbol_data in enumerate(stats['top_symbols'][:10], 1):
                    symbol = symbol_data['symbol']
                    count = symbol_data['count']
                    print(f"  {idx:2d}. {symbol}: {count:,} bản ghi")

        print("\n🎉 Database giá lịch sử đã sẵn sàng sử dụng!")
        print(f"File database được lưu tại: {default_db_path()}")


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
