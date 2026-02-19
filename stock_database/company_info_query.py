"""
Module truy vấn thông tin doanh nghiệp từ database
"""

import pandas as pd
import logging
from typing import List, Dict, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)

class CompanyInfoQuery:
    """
    Class chịu trách nhiệm truy vấn thông tin doanh nghiệp từ database
    """
    
    def __init__(self, db_connection):
        """
        Khởi tạo query manager
        
        Args:
            db_connection: Kết nối database SQLite
        """
        self.conn = db_connection
    
    def get_company_overview(self, symbol: str) -> pd.DataFrame:
        """
        Lấy thông tin tổng quan công ty
        
        Args:
            symbol: Mã cổ phiếu
            
        Returns:
            pd.DataFrame: Thông tin tổng quan công ty
        """
        try:
            query = '''
                SELECT * FROM company_overview 
                WHERE symbol = ?
                ORDER BY updated_at DESC
            '''
            df = pd.read_sql_query(query, self.conn, params=(symbol,))
            logger.info(f"Đã lấy {len(df)} bản ghi thông tin tổng quan cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy thông tin tổng quan cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_shareholders(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """
        Lấy thông tin cổ đông lớn
        
        Args:
            symbol: Mã cổ phiếu
            limit: Giới hạn số bản ghi
            
        Returns:
            pd.DataFrame: Thông tin cổ đông lớn
        """
        try:
            query = '''
                SELECT * FROM shareholders 
                WHERE symbol = ?
                ORDER BY share_own_percent DESC
            '''
            if limit:
                query += f" LIMIT {limit}"
            
            df = pd.read_sql_query(query, self.conn, params=(symbol,))
            logger.info(f"Đã lấy {len(df)} bản ghi cổ đông lớn cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy cổ đông lớn cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_officers(self, symbol: str, filter_by: str = 'working', limit: int = None) -> pd.DataFrame:
        """
        Lấy thông tin ban lãnh đạo
        
        Args:
            symbol: Mã cổ phiếu
            filter_by: Lọc theo trạng thái (working/resigned/all)
            limit: Giới hạn số bản ghi
            
        Returns:
            pd.DataFrame: Thông tin ban lãnh đạo
        """
        try:
            query = '''
                SELECT * FROM officers 
                WHERE symbol = ? AND status = ?
                ORDER BY update_date DESC
            '''
            if filter_by == 'all':
                query = '''
                    SELECT * FROM officers 
                    WHERE symbol = ?
                    ORDER BY update_date DESC
                '''
            
            if limit:
                query += f" LIMIT {limit}"
            
            params = (symbol,) if filter_by == 'all' else (symbol, filter_by)
            df = pd.read_sql_query(query, self.conn, params=params)
            logger.info(f"Đã lấy {len(df)} bản ghi ban lãnh đạo cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy ban lãnh đạo cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_subsidiaries(self, symbol: str, filter_by: str = 'all', limit: int = None) -> pd.DataFrame:
        """
        Lấy thông tin công ty con
        
        Args:
            symbol: Mã cổ phiếu
            filter_by: Lọc theo loại (all/subsidiary)
            limit: Giới hạn số bản ghi
            
        Returns:
            pd.DataFrame: Thông tin công ty con
        """
        try:
            query = '''
                SELECT * FROM subsidiaries 
                WHERE symbol = ?
                ORDER BY ownership_percent DESC
            '''
            if filter_by == 'subsidiary':
                query += " AND type = 'công ty con'"
            
            if limit:
                query += f" LIMIT {limit}"
            
            df = pd.read_sql_query(query, self.conn, params=(symbol,))
            logger.info(f"Đã lấy {len(df)} bản ghi công ty con cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy công ty con cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_events(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """
        Lấy thông tin sự kiện
        
        Args:
            symbol: Mã cổ phiếu
            limit: Giới hạn số bản ghi
            
        Returns:
            pd.DataFrame: Thông tin sự kiện
        """
        try:
            query = '''
                SELECT * FROM events 
                WHERE symbol = ?
                ORDER BY public_date DESC
            '''
            if limit:
                query += f" LIMIT {limit}"
            
            df = pd.read_sql_query(query, self.conn, params=(symbol,))
            logger.info(f"Đã lấy {len(df)} bản ghi sự kiện cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy sự kiện cho {symbol}: {e}")
            return pd.DataFrame()
    
    def get_news(self, symbol: str, limit: int = None) -> pd.DataFrame:
        """
        Lấy thông tin tin tức
        
        Args:
            symbol: Mã cổ phiếu
            limit: Giới hạn số bản ghi
            
        Returns:
            pd.DataFrame: Thông tin tin tức
        """
        try:
            query = '''
                SELECT * FROM news 
                WHERE symbol = ?
                ORDER BY public_date DESC
            '''
            if limit:
                query += f" LIMIT {limit}"
            
            df = pd.read_sql_query(query, self.conn, params=(symbol,))
            logger.info(f"Đã lấy {len(df)} bản ghi tin tức cho {symbol}")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy tin tức cho {symbol}: {e}")
            return pd.DataFrame()

    def search_companies_by_shareholder(self, shareholder_name: str, limit: int = 10) -> pd.DataFrame:
        """
        Tìm kiếm công ty theo tên cổ đông lớn
        
        Args:
            shareholder_name: Tên cổ đông
            limit: Giới hạn kết quả
            
        Returns:
            pd.DataFrame: Danh sách công ty có cổ đông này
        """
        try:
            query = '''
                SELECT DISTINCT s.ticker, s.organ_name, sh.share_holder, sh.quantity, sh.share_own_percent
                FROM stocks s
                JOIN shareholders sh ON s.ticker = sh.symbol
                WHERE sh.share_holder LIKE ?
                ORDER BY sh.share_own_percent DESC
                LIMIT ?
            '''
            df = pd.read_sql_query(query, self.conn, params=(f'%{shareholder_name}%', limit))
            logger.info(f"Tìm thấy {len(df)} công ty có cổ đông '{shareholder_name}'")
            return df
        except Exception as e:
            logger.error(f"Lỗi tìm kiếm theo cổ đông: {e}")
            return pd.DataFrame()
    
    def search_companies_by_officer(self, officer_name: str, limit: int = 10) -> pd.DataFrame:
        """
        Tìm kiếm công ty theo tên lãnh đạo
        
        Args:
            officer_name: Tên lãnh đạo
            limit: Giới hạn kết quả
            
        Returns:
            pd.DataFrame: Danh sách công ty có lãnh đạo này
        """
        try:
            query = '''
                SELECT DISTINCT s.ticker, s.organ_name, o.officer_name, o.officer_position
                FROM stocks s
                JOIN officers o ON s.ticker = o.symbol
                WHERE o.officer_name LIKE ?
                ORDER BY o.update_date DESC
                LIMIT ?
            '''
            df = pd.read_sql_query(query, self.conn, params=(f'%{officer_name}%', limit))
            logger.info(f"Tìm thấy {len(df)} công ty có lãnh đạo '{officer_name}'")
            return df
        except Exception as e:
            logger.error(f"Lỗi tìm kiếm theo lãnh đạo: {e}")
            return pd.DataFrame()
    
    def get_companies_with_recent_news(self, days: int = 7, limit: int = 20) -> pd.DataFrame:
        """
        Lấy danh sách công ty có tin tức gần đây
        
        Args:
            days: Số ngày gần đây
            limit: Giới hạn kết quả
            
        Returns:
            pd.DataFrame: Danh sách công ty có tin tức mới
        """
        try:
            query = '''
                SELECT DISTINCT s.ticker, s.organ_name, n.news_title, n.public_date
                FROM stocks s
                JOIN news n ON s.ticker = n.symbol
                WHERE n.public_date >= datetime('now', '-{} days')
                ORDER BY n.public_date DESC
                LIMIT ?
            '''.format(days)
            df = pd.read_sql_query(query, self.conn, params=(limit,))
            logger.info(f"Tìm thấy {len(df)} công ty có tin tức trong {days} ngày gần đây")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy công ty có tin tức gần đây: {e}")
            return pd.DataFrame()
    
    def get_companies_with_recent_events(self, days: int = 30, limit: int = 20) -> pd.DataFrame:
        """
        Lấy danh sách công ty có sự kiện gần đây
        
        Args:
            days: Số ngày gần đây
            limit: Giới hạn kết quả
            
        Returns:
            pd.DataFrame: Danh sách công ty có sự kiện mới
        """
        try:
            query = '''
                SELECT DISTINCT s.ticker, s.organ_name, e.event_title, e.public_date
                FROM stocks s
                JOIN events e ON s.ticker = e.symbol
                WHERE e.public_date >= date('now', '-{} days')
                ORDER BY e.public_date DESC
                LIMIT ?
            '''.format(days)
            df = pd.read_sql_query(query, self.conn, params=(limit,))
            logger.info(f"Tìm thấy {len(df)} công ty có sự kiện trong {days} ngày gần đây")
            return df
        except Exception as e:
            logger.error(f"Lỗi lấy công ty có sự kiện gần đây: {e}")
            return pd.DataFrame()
    
    def get_company_summary(self, symbol: str) -> Dict:
        """
        Lấy tóm tắt thông tin doanh nghiệp
        
        Args:
            symbol: Mã cổ phiếu
            
        Returns:
            Dict: Tóm tắt thông tin doanh nghiệp
        """
        try:
            summary = {
                'symbol': symbol,
                'overview': self.get_company_overview(symbol),
                'shareholders_count': len(self.get_shareholders(symbol)),
                'officers_count': len(self.get_officers(symbol)),
                'subsidiaries_count': len(self.get_subsidiaries(symbol)),
                'events_count': len(self.get_events(symbol)),
                'news_count': len(self.get_news(symbol))
            }
            logger.info(f"Đã lấy tóm tắt thông tin doanh nghiệp cho {symbol}")
            return summary
        except Exception as e:
            logger.error(f"Lỗi lấy tóm tắt thông tin doanh nghiệp cho {symbol}: {e}")
            return {}
    
    def export_company_info(self, symbol: str, file_path: str, format: str = 'excel') -> bool:
        """
        Xuất thông tin doanh nghiệp ra file
        
        Args:
            symbol: Mã cổ phiếu
            file_path: Đường dẫn file
            format: Định dạng file (excel/csv)
            
        Returns:
            bool: Thành công hay không
        """
        try:
            # Lấy tất cả thông tin
            overview = self.get_company_overview(symbol)
            shareholders = self.get_shareholders(symbol)
            officers = self.get_officers(symbol)
            subsidiaries = self.get_subsidiaries(symbol)
            events = self.get_events(symbol)
            news = self.get_news(symbol)

            # Tạo writer
            if format.lower() == 'excel':
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    if not overview.empty:
                        overview.to_excel(writer, sheet_name='Tong_quan', index=False)
                    if not shareholders.empty:
                        shareholders.to_excel(writer, sheet_name='Co_dong_lon', index=False)
                    if not officers.empty:
                        officers.to_excel(writer, sheet_name='Ban_lanh_dao', index=False)
                    if not subsidiaries.empty:
                        subsidiaries.to_excel(writer, sheet_name='Cong_ty_con', index=False)
                    if not events.empty:
                        events.to_excel(writer, sheet_name='Su_kien', index=False)
                    if not news.empty:
                        news.to_excel(writer, sheet_name='Tin_tuc', index=False)
            else:  # CSV
                # Export từng bảng riêng
                if not overview.empty:
                    overview.to_csv(file_path.replace('.xlsx', '_tong_quan.csv'), index=False)
                if not shareholders.empty:
                    shareholders.to_csv(file_path.replace('.xlsx', '_co_dong_lon.csv'), index=False)
                if not officers.empty:
                    officers.to_csv(file_path.replace('.xlsx', '_ban_lanh_dao.csv'), index=False)
                if not subsidiaries.empty:
                    subsidiaries.to_csv(file_path.replace('.xlsx', '_cong_ty_con.csv'), index=False)
                if not events.empty:
                    events.to_csv(file_path.replace('.xlsx', '_su_kien.csv'), index=False)
                if not news.empty:
                    news.to_csv(file_path.replace('.xlsx', '_tin_tuc.csv'), index=False)

            logger.info(f"Đã xuất thông tin doanh nghiệp {symbol} ra file {file_path}")
            return True
        except Exception as e:
            logger.error(f"Lỗi xuất thông tin doanh nghiệp {symbol}: {e}")
            return False
    
    def get_update_statistics(self) -> Dict:
        """
        Lấy thống kê cập nhật thông tin doanh nghiệp
        
        Returns:
            Dict: Thống kê cập nhật
        """
        try:
            stats = {}

            # Thống kê cho từng bảng
            tables = ['company_overview', 'shareholders', 'officers', 'subsidiaries',
                     'events', 'news']

            for table in tables:
                count_query = f"SELECT COUNT(*) as count FROM {table}"
                result = self.conn.execute(count_query).fetchone()
                stats[table] = result['count'] if result else 0

                # Lấy thời gian cập nhật cuối cùng
                # Note: Database chỉ chứa listed stocks (delisted đã bị bỏ qua)
                if table == 'company_overview':
                    time_query = f"SELECT MAX(updated_at) as last_update FROM {table} WHERE symbol IN (SELECT ticker FROM stocks)"
                else:
                    time_query = f"SELECT MAX(created_at) as last_update FROM {table} WHERE symbol IN (SELECT ticker FROM stocks)"

                time_result = self.conn.execute(time_query).fetchone()
                stats[f"{table}_last_update"] = time_result['last_update'] if time_result else None

            logger.info("Đã lấy thống kê cập nhật thông tin doanh nghiệp")
            return stats
        except Exception as e:
            logger.error(f"Lỗi lấy thống kê cập nhật: {e}")
            return {}