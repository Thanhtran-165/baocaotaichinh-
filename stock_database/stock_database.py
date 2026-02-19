"""
Class chính để quản lý database cổ phiếu
"""

import sqlite3
import pandas as pd
from datetime import datetime
import logging
from typing import List, Dict, Optional, Union
from .schema import CREATE_TABLES_SQL, CREATE_INDEXES_SQL, DEFAULT_EXCHANGES, DEFAULT_INDICES
from .data_updater_fixed import DataUpdater
from .query_manager_final import QueryManager
from .price_history_updater import PriceHistoryUpdater
from .company_info_updater import CompanyInfoUpdater
from .events_news_updater import EventsNewsUpdater
from .company_info_query import CompanyInfoQuery
from .financial_reports_updater import FinancialReportsUpdater
from .financial_reports_query import FinancialReportsQuery

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockDatabase:
    """
    Class quản lý database cổ phiếu Việt Nam
    Sử dụng VNSTOCK API để lấy dữ liệu và SQLite để lưu trữ
    """
    
    def __init__(self, db_path: str = 'stock_data.db'):
        """
        Khởi tạo database
        
        Args:
            db_path: Đường dẫn đến file database
        """
        self.db_path = db_path
        self.conn = None
        self.connect()
        self.init_database()
        
        # Khởi tạo các manager
        self.updater = DataUpdater(self.conn)
        self.query_manager = QueryManager(self.conn)
        self.price_updater = PriceHistoryUpdater(self.conn)
        self.company_updater = CompanyInfoUpdater(self.conn, requests_per_minute=60)
        self.events_news_updater = EventsNewsUpdater(self.conn, requests_per_minute=60)
        self.company_query = CompanyInfoQuery(self.conn)

        # Lazy initialization cho financial_reports (có thể cần vnstock_data)
        self._financial_updater = None
        self._financial_query = FinancialReportsQuery(self.conn)
    
    def connect(self):
        """Kết nối đến database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # Cho phép truy cập dữ liệu theo tên cột
            logger.info(f"Đã kết nối đến database: {self.db_path}")
        except Exception as e:
            logger.error(f"Lỗi kết nối database: {e}")
            raise
    
    def init_database(self):
        """Khởi tạo cấu trúc database"""
        try:
            # Tạo các bảng
            for table_name, sql in CREATE_TABLES_SQL.items():
                self.conn.execute(sql)
                logger.info(f"Đã tạo bảng: {table_name}")
            
            # Tạo các index
            for index_sql in CREATE_INDEXES_SQL:
                self.conn.execute(index_sql)
            
            # Chèn dữ liệu mặc định
            self._insert_default_data()
            
            self.conn.commit()
            logger.info("Khởi tạo database thành công")
            
        except Exception as e:
            logger.error(f"Lỗi khởi tạo database: {e}")
            self.conn.rollback()
            raise
    
    def _insert_default_data(self):
        """Chèn dữ liệu mặc định vào database"""
        try:
            # Chèn sàn giao dịch mặc định
            for exchange_data in DEFAULT_EXCHANGES:
                self.conn.execute('''
                    INSERT OR IGNORE INTO exchanges (exchange, exchange_name, exchange_code)
                    VALUES (?, ?, ?)
                ''', exchange_data)
            
            # Chỉ chỉ số mặc định
            for index_data in DEFAULT_INDICES:
                self.conn.execute('''
                    INSERT OR IGNORE INTO indices (index_code, index_name, description, group_name, index_id, sector_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', index_data)
                
        except Exception as e:
            logger.error(f"Lỗi chèn dữ liệu mặc định: {e}")
            raise
    
    def log_update(self, table_name: str, records_count: int, status: str = 'success'):
        """Ghi log cập nhật dữ liệu"""
        try:
            self.conn.execute('''
                INSERT INTO update_log (table_name, records_updated, status)
                VALUES (?, ?, ?)
            ''', (table_name, records_count, status))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Lỗi ghi log: {e}")
    
    def close(self):
        """Đóng kết nối database"""
        if self.conn:
            self.conn.close()
            logger.info("Đã đóng kết nối database")
    
    def __enter__(self):
        """Context manager support"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager support"""
        self.close()
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """
        Thực hiện câu lệnh SQL và trả về kết quả
        
        Args:
            query: Câu lệnh SQL
            params: Tham số cho câu lệnh
            
        Returns:
            List[Dict]: Danh sách kết quả
        """
        try:
            cursor = self.conn.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Lỗi thực hiện query: {e}")
            raise
    
    def get_last_update_time(self, table_name: str) -> Optional[str]:
        """
        Lấy thời gian cập nhật cuối cùng của bảng
        
        Args:
            table_name: Tên bảng
            
        Returns:
            str: Thời gian cập nhật cuối cùng hoặc None
        """
        try:
            result = self.execute_query('''
                SELECT update_time FROM update_log 
                WHERE table_name = ? 
                ORDER BY update_time DESC 
                LIMIT 1
            ''', (table_name,))
            return result[0]['update_time'] if result else None
        except Exception as e:
            logger.error(f"Lỗi lấy thời gian cập nhật: {e}")
            return None
    
    def get_table_info(self, table_name: str) -> pd.DataFrame:
        """
        Lấy thông tin cấu trúc bảng
        
        Args:
            table_name: Tên bảng
            
        Returns:
            pd.DataFrame: Thông tin cấu trúc bảng
        """
        try:
            query = f"PRAGMA table_info({table_name})"
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Lỗi lấy thông tin bảng: {e}")
            return pd.DataFrame()
    
    def get_all_tables(self) -> List[str]:
        """
        Lấy danh sách tất cả các bảng trong database
        
        Returns:
            List[str]: Danh sách tên bảng
        """
        try:
            result = self.execute_query("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            return [row['name'] for row in result]
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách bảng: {e}")
            return []
    
    def get_database_stats(self) -> Dict:
        """
        Lấy thống kê về database
        
        Returns:
            Dict: Thống kê database
        """
        stats = {}
        try:
            tables = self.get_all_tables()
            for table in tables:
                count = self.execute_query(f"SELECT COUNT(*) as count FROM {table}")
                stats[table] = count[0]['count']
            
            # Thêm thông tin về lần cập nhật cuối
            stats['last_updates'] = {}
            for table in tables:
                last_update = self.get_last_update_time(table)
                if last_update:
                    stats['last_updates'][table] = last_update
                    
        except Exception as e:
            logger.error(f"Lỗi lấy thống kê database: {e}")
        
        return stats
    
    # === PHƯƠNG THỨC CẬP NHẬT DỮ LIỆU ===
    
    def update_all_data(self) -> Dict[str, int]:
        """
        Cập nhật tất cả dữ liệu từ VNSTOCK API
        
        Returns:
            Dict[str, int]: Số lượng bản ghi đã cập nhật cho từng bảng
        """
        try:
            results = self.updater.update_all_data()
            
            # Ghi log cập nhật
            for table, count in results.items():
                self.log_update(table, count)
            
            return results
        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả dữ liệu: {e}")
            return {}
    
    def update_stocks(self) -> int:
        """Cập nhật danh sách cổ phiếu"""
        try:
            count = self.updater.update_all_symbols()
            self.log_update('stocks', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật cổ phiếu: {e}")
            return 0
    
    def update_exchanges(self) -> int:
        """Cập nhật thông tin sàn giao dịch"""
        try:
            count = self.updater.update_symbols_by_exchange()
            self.log_update('stock_exchange', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật sàn giao dịch: {e}")
            return 0
    
    def update_indices(self) -> int:
        """Cập nhật thông tin chỉ số"""
        try:
            count = self.updater.update_indices()
            self.log_update('indices', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật chỉ số: {e}")
            return 0
    
    def update_industries(self) -> int:
        """Cập nhật thông tin ngành"""
        try:
            count = self.updater.update_industries()
            self.log_update('industries', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật ngành: {e}")
            return 0
    
    # === PHƯƠNG THỨC TRUY VẤN DỮ LIỆU ===
    
    def get_all_stocks(self) -> pd.DataFrame:
        """Lấy tất cả cổ phiếu"""
        return self.query_manager.get_all_stocks()
    
    def get_listed_stocks(self) -> pd.DataFrame:
        """Lấy danh sách cổ phiếu đang niêm yết"""
        return self.query_manager.get_listed_stocks()
    
    def get_stocks_by_exchange(self, exchange: str) -> pd.DataFrame:
        """Lấy cổ phiếu theo sàn"""
        return self.query_manager.get_stocks_by_exchange(exchange)
    
    def get_stocks_by_index(self, index_code: str) -> pd.DataFrame:
        """Lấy cổ phiếu theo chỉ số"""
        return self.query_manager.get_stocks_by_index(index_code)
    
    def get_stocks_by_industry(self, icb_code: str = None, industry_name: str = None) -> pd.DataFrame:
        """Lấy cổ phiếu theo ngành"""
        return self.query_manager.get_stocks_by_industry(icb_code, industry_name)
    
    def get_stock_info(self, ticker: str) -> Dict:
        """Lấy thông tin chi tiết một cổ phiếu"""
        return self.query_manager.get_stock_info(ticker)
    
    def get_all_exchanges(self) -> pd.DataFrame:
        """Lấy tất cả sàn giao dịch"""
        return self.query_manager.get_all_exchanges()
    
    def get_all_indices(self) -> pd.DataFrame:
        """Lấy tất cả chỉ số"""
        return self.query_manager.get_all_indices()
    
    def get_indices_by_group(self, group_name: str) -> pd.DataFrame:
        """Lấy chỉ số theo nhóm"""
        return self.query_manager.get_indices_by_group(group_name)
    
    def get_all_industries(self) -> pd.DataFrame:
        """Lấy tất cả ngành"""
        return self.query_manager.get_all_industries()
    
    def search_stocks(self, keyword: str, search_type: str = 'all') -> pd.DataFrame:
        """Tìm kiếm cổ phiếu"""
        return self.query_manager.search_stocks(keyword, search_type)
    
    def get_stock_statistics(self) -> Dict:
        """Lấy thống kê cổ phiếu"""
        return self.query_manager.get_stock_statistics()
    
    # === PHƯƠNG THỨC CẬP NHẬT DỮ LIỆU GIÁ LỊCH SỬ ===
    
    def update_symbol_price_history(self, symbol: str, start_date: str = '2000-01-01',
                                end_date: str = None) -> int:
        """Cập nhật dữ liệu giá lịch sử cho một symbol"""
        return self.price_updater.update_symbol_price_history(symbol, start_date, end_date)
    
    def update_all_stocks_price_history(self, start_date: str = '2000-01-01',
                                    end_date: str = None) -> Dict[str, int]:
        """Cập nhật dữ liệu giá lịch sử cho tất cả cổ phiếu"""
        return self.price_updater.update_all_stocks_price_history(start_date, end_date)
    
    def update_indices_price_history(self, start_date: str = '2000-01-01',
                                 end_date: str = None) -> Dict[str, int]:
        """Cập nhật dữ liệu giá lịch sử cho các chỉ số"""
        return self.price_updater.update_indices_price_history(start_date, end_date)
    
    def update_all_price_history(self, start_date: str = '2000-01-01',
                              end_date: str = None) -> Dict[str, int]:
        """Cập nhật dữ liệu giá lịch sử cho cả cổ phiếu và chỉ số"""
        return self.price_updater.update_all_price_history(start_date, end_date)
    
    def update_stocks_and_price_history(self, start_date: str = '2000-01-01',
                                     end_date: str = None) -> Dict[str, int]:
        """
        Cập nhật thông tin cổ phiếu và dữ liệu giá lịch sử trong một dòng công việc liên tục
        Tự động lọc cổ phiếu listed/delisted và chỉ tải dữ liệu giá cho cổ phiếu đang niêm yết
        """
        return self.updater.update_stocks_and_price_history(start_date, end_date)
    
    # === PHƯƠNG THỨC TRUY VẤN DỮ LIỆU GIÁ LỊCH SỬ ===
    
    def get_price_history(self, symbol: str, start_date: str = None,
                        end_date: str = None) -> pd.DataFrame:
        """Lấy dữ liệu giá lịch sử từ database"""
        return self.price_updater.get_price_history(symbol, start_date, end_date)
    
    def get_price_statistics(self) -> Dict:
        """Lấy thống kê về dữ liệu giá"""
        return self.price_updater.get_price_statistics()
    
    # === PHƯƠNG THỨC CẬP NHẬT THÔNG TIN DOANH NGHIỆP ===
    
    def update_company_overview(self, symbol: str) -> int:
        """Cập nhật thông tin tổng quan công ty"""
        try:
            count = self.company_updater.update_company_overview(symbol)
            self.log_update('company_overview', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật thông tin tổng quan {symbol}: {e}")
            return 0
    
    def update_shareholders(self, symbol: str) -> int:
        """Cập nhật thông tin cổ đông lớn"""
        try:
            count = self.company_updater.update_shareholders(symbol)
            self.log_update('shareholders', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật cổ đông lớn {symbol}: {e}")
            return 0
    
    def update_officers(self, symbol: str, filter_by: str = 'working') -> int:
        """Cập nhật thông tin ban lãnh đạo"""
        try:
            count = self.company_updater.update_officers(symbol, filter_by)
            self.log_update('officers', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật ban lãnh đạo {symbol}: {e}")
            return 0
    
    def update_subsidiaries(self, symbol: str, filter_by: str = 'all') -> int:
        """Cập nhật thông tin công ty con"""
        try:
            count = self.company_updater.update_subsidiaries(symbol, filter_by)
            self.log_update('subsidiaries', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật công ty con {symbol}: {e}")
            return 0
    
    def update_events(self, symbol: str) -> int:
        """Cập nhật thông tin sự kiện"""
        try:
            count = self.company_updater.update_events(symbol)
            self.log_update('events', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật sự kiện {symbol}: {e}")
            return 0
    
    def update_news(self, symbol: str) -> int:
        """Cập nhật thông tin tin tức"""
        try:
            count = self.company_updater.update_news(symbol)
            self.log_update('news', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật tin tức {symbol}: {e}")
            return 0

    def update_all_company_info(self, symbol: str) -> Dict[str, int]:
        """Cập nhật tất cả thông tin doanh nghiệp cho một mã cổ phiếu"""
        try:
            results = self.company_updater.update_all_company_info(symbol)
            
            # Ghi log cho từng loại thông tin
            for table, count in results.items():
                self.log_update(f'company_{table}', count)
            
            return results
        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả thông tin doanh nghiệp {symbol}: {e}")
            return {}
    
    def update_multiple_companies_info(self, symbols: List[str]) -> Dict[str, Dict[str, int]]:
        """Cập nhật thông tin doanh nghiệp cho nhiều mã cổ phiếu"""
        try:
            return self.company_updater.update_multiple_companies(symbols)
        except Exception as e:
            logger.error(f"Lỗi cập nhật thông tin nhiều công ty: {e}")
            return {}
    
    def update_all_listed_companies_info(self) -> Dict[str, int]:
        """Cập nhật thông tin doanh nghiệp cho tất cả cổ phiếu đang niêm yết"""
        try:
            results = self.company_updater.update_all_listed_companies()
            
            # Ghi log cho từng loại thông tin
            for table, count in results.items():
                self.log_update(f'company_{table}', count)
            
            return results
        except Exception as e:
            logger.error(f"Lỗi cập nhật thông tin tất cả công ty: {e}")
            return {}
    
    # === PHƯƠNG THỨC TRUY VẤN THÔNG TIN DOANH NGHIỆP ===
    
    def get_company_overview(self, symbol: str) -> pd.DataFrame:
        """Lấy thông tin tổng quan công ty"""
        return self.company_query.get_company_overview(symbol)
    
    def get_shareholders(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """Lấy thông tin cổ đông lớn"""
        return self.company_query.get_shareholders(symbol, limit)
    
    def get_officers(self, symbol: str, filter_by: str = 'working', limit: int = None) -> pd.DataFrame:
        """Lấy thông tin ban lãnh đạo"""
        return self.company_query.get_officers(symbol, filter_by, limit)
    
    def get_subsidiaries(self, symbol: str, filter_by: str = 'all', limit: int = None) -> pd.DataFrame:
        """Lấy thông tin công ty con"""
        return self.company_query.get_subsidiaries(symbol, filter_by, limit)
    
    def get_events(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """Lấy thông tin sự kiện"""
        return self.company_query.get_events(symbol, limit)
    
    def get_news(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """Lấy thông tin tin tức"""
        return self.company_query.get_news(symbol, limit)

    def search_companies_by_shareholder(self, shareholder_name: str, limit: int = 10) -> pd.DataFrame:
        """Tìm kiếm công ty theo tên cổ đông lớn"""
        return self.company_query.search_companies_by_shareholder(shareholder_name, limit)
    
    def search_companies_by_officer(self, officer_name: str, limit: int = 10) -> pd.DataFrame:
        """Tìm kiếm công ty theo tên lãnh đạo"""
        return self.company_query.search_companies_by_officer(officer_name, limit)
    
    def get_companies_with_recent_news(self, days: int = 7, limit: int = 20) -> pd.DataFrame:
        """Lấy danh sách công ty có tin tức gần đây"""
        return self.company_query.get_companies_with_recent_news(days, limit)
    
    def get_companies_with_recent_events(self, days: int = 30, limit: int = 20) -> pd.DataFrame:
        """Lấy danh sách công ty có sự kiện gần đây"""
        return self.company_query.get_companies_with_recent_events(days, limit)
    
    def get_company_summary(self, symbol: str) -> Dict:
        """Lấy tóm tắt thông tin doanh nghiệp"""
        return self.company_query.get_company_summary(symbol)
    
    def export_company_info(self, symbol: str, file_path: str, format: str = 'excel') -> bool:
        """Xuất thông tin doanh nghiệp ra file"""
        return self.company_query.export_company_info(symbol, file_path, format)
    
    def get_company_update_statistics(self) -> Dict:
        """Lấy thống kê cập nhật thông tin doanh nghiệp"""
        return self.company_query.get_update_statistics()
    
    # === PHƯƠNG THỨC CẬP NHẬT TỰ ĐỘNG ===
    
    def schedule_auto_update(self, months_interval: int = 3):
        """
        Lên lịch cập nhật tự động thông tin doanh nghiệp
        
        Args:
            months_interval: Khoảng thời gian cập nhật (tháng), mặc định 3 tháng
        """
        try:
            logger.info(f"Đặt lịch cập nhật tự động thông tin doanh nghiệp mỗi {months_interval} tháng")
            
            # Kiểm tra lần cập nhật cuối cùng
            last_update = self.get_last_update_time('company_overview')
            
            if last_update:
                # Chuyển đổi timestamp sang datetime
                from datetime import datetime, timedelta
                last_update_dt = datetime.strptime(last_update, '%Y-%m-%d %H:%M:%S')
                next_update = last_update_dt + timedelta(days=months_interval * 30)
                
                if datetime.now() >= next_update:
                    logger.info("Đến hạn cập nhật, bắt đầu cập nhật tự động...")
                    results = self.update_all_listed_companies_info()
                    total_records = sum(results.values())
                    logger.info(f"Hoàn thành cập nhật tự động {total_records} bản ghi")
                else:
                    days_remaining = (next_update - datetime.now()).days
                    logger.info(f"Còn {days_remaining} ngày đến lần cập nhật tiếp theo")
            else:
                logger.info("Chưa có dữ liệu, thực hiện cập nhật lần đầu...")
                results = self.update_all_listed_companies_info()
                total_records = sum(results.values())
                logger.info(f"Hoàn thành cập nhật lần đầu {total_records} bản ghi")
                
        except Exception as e:
            logger.error(f"Lỗi đặt lịch cập nhật tự động: {e}")
    
    def check_and_auto_update(self, months_interval: int = 3) -> bool:
        """
        Kiểm tra và thực hiện cập nhật tự động nếu đến hạn
        
        Args:
            months_interval: Khoảng thời gian cập nhật (tháng), mặc định 3 tháng
            
        Returns:
            bool: True nếu đã cập nhật, False nếu chưa đến hạn
        """
        try:
            last_update = self.get_last_update_time('company_overview')
            
            if not last_update:
                logger.info("Chưa có dữ liệu, thực hiện cập nhật...")
                self.update_all_listed_companies_info()
                return True
            
            from datetime import datetime, timedelta
            last_update_dt = datetime.strptime(last_update, '%Y-%m-%d %H:%M:%S')
            next_update = last_update_dt + timedelta(days=months_interval * 30)
            
            if datetime.now() >= next_update:
                logger.info("Đến hạn cập nhật, bắt đầu cập nhật...")
                self.update_all_listed_companies_info()
                return True
            else:
                days_remaining = (next_update - datetime.now()).days
                logger.info(f"Chưa đến hạn cập nhật, còn {days_remaining} ngày")
                return False
                
        except Exception as e:
            logger.error(f"Lỗi kiểm tra cập nhật tự động: {e}")
            return False

    # === PHƯƠNG THỨC BÁO CÁO TÀI CHÍNH ===

    @property
    def financial_updater(self) -> FinancialReportsUpdater:
        """Lazy initialization cho FinancialReportsUpdater"""
        if self._financial_updater is None:
            # Sử dụng 30 requests/phút cho VCI (CONSERVATIVE - AN TOÀN TUYỆT ĐỐI)
            self._financial_updater = FinancialReportsUpdater(self.conn, requests_per_minute=30)
        return self._financial_updater

    @property
    def financial_query(self) -> FinancialReportsQuery:
        """Getter cho FinancialReportsQuery"""
        return self._financial_query

    def update_balance_sheet(self, symbol: str, period: str = 'year') -> int:
        """Cập nhật bảng cân đối kế toán"""
        try:
            count = self.financial_updater.update_balance_sheet(symbol, period)
            self.log_update('balance_sheet', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật bảng cân đối kế toán {symbol}: {e}")
            return 0

    def update_income_statement(self, symbol: str, period: str = 'year') -> int:
        """Cập nhật báo cáo kết quả kinh doanh"""
        try:
            count = self.financial_updater.update_income_statement(symbol, period)
            self.log_update('income_statement', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật báo cáo kết quả kinh doanh {symbol}: {e}")
            return 0

    def update_cash_flow_statement(self, symbol: str, period: str = 'year') -> int:
        """Cập nhật báo cáo lưu chuyển tiền tệ"""
        try:
            count = self.financial_updater.update_cash_flow_statement(symbol, period)
            self.log_update('cash_flow_statement', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật báo cáo lưu chuyển tiền tệ {symbol}: {e}")
            return 0

    def update_financial_ratios(self, symbol: str, period: str = 'year') -> int:
        """Cập nhật chỉ số tài chính"""
        try:
            count = self.financial_updater.update_financial_ratios(symbol, period)
            self.log_update('financial_ratios', count)
            return count
        except Exception as e:
            logger.error(f"Lỗi cập nhật chỉ số tài chính {symbol}: {e}")
            return 0

    def update_all_financial_reports(self, symbol: str, period: str = 'year') -> Dict[str, int]:
        """Cập nhật tất cả báo cáo tài chính cho một mã cổ phiếu"""
        try:
            results = self.financial_updater.update_all_financial_reports(symbol, period)

            # Ghi log cho từng loại báo cáo
            for table, count in results.items():
                self.log_update(f'financial_{table}', count)

            return results
        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả báo cáo tài chính {symbol}: {e}")
            return {}

    def get_balance_sheet(self, symbol: str, year: int = None, quarter: int = None, period: str = None) -> pd.DataFrame:
        """Lấy bảng cân đối kế toán"""
        return self.financial_query.get_balance_sheet(symbol, year, quarter, period)

    def get_income_statement(self, symbol: str, year: int = None, quarter: int = None, period: str = None) -> pd.DataFrame:
        """Lấy báo cáo kết quả kinh doanh"""
        return self.financial_query.get_income_statement(symbol, year, quarter, period)

    def get_cash_flow_statement(self, symbol: str, year: int = None, quarter: int = None, period: str = None) -> pd.DataFrame:
        """Lấy báo cáo lưu chuyển tiền tệ"""
        return self.financial_query.get_cash_flow_statement(symbol, year, quarter, period)

    def get_financial_ratios(self, symbol: str, year: int = None, quarter: int = None, period: str = None) -> pd.DataFrame:
        """Lấy chỉ số tài chính"""
        return self.financial_query.get_financial_ratios(symbol, year, quarter, period)

    def get_all_financial_reports(self, symbol: str, year: int = None, quarter: int = None, period: str = None) -> Dict[str, pd.DataFrame]:
        """Lấy tất cả báo cáo tài chính"""
        return self.financial_query.get_all_financial_reports(symbol, year, quarter, period)

    def get_financial_summary(self, symbol: str) -> Dict:
        """Lấy tóm tắt thông tin tài chính"""
        return self.financial_query.get_financial_summary(symbol)
