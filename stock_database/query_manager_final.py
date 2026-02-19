"""
Module quản lý các truy vấn dữ liệu từ database - phiên bản cuối cùng
"""

import pandas as pd
import logging
from typing import List, Dict, Optional, Union

logger = logging.getLogger(__name__)

class QueryManager:
    """
    Class chịu trách nhiệm truy vấn dữ liệu từ database
    """
    
    def __init__(self, db_connection):
        """
        Khởi tạo query manager
        
        Args:
            db_connection: Kết nối database SQLite
        """
        self.conn = db_connection
    
    def get_all_stocks(self) -> pd.DataFrame:
        """
        Lấy tất cả cổ phiếu
        
        Returns:
            pd.DataFrame: Danh sách tất cả cổ phiếu
        """
        try:
            query = '''
                SELECT s.*,
                       GROUP_CONCAT(DISTINCT se.exchange) as exchanges
                FROM stocks s
                LEFT JOIN stock_exchange se ON s.ticker = se.ticker
                WHERE LENGTH(s.ticker) = 3
                  AND s.ticker GLOB '[A-Z][A-Z][A-Z]'
                GROUP BY s.ticker
                ORDER BY s.ticker
            '''
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Lỗi lấy tất cả cổ phiếu: {e}")
            return pd.DataFrame()
    
    def get_stocks_by_exchange(self, exchange: str) -> pd.DataFrame:
        """
        Lấy cổ phiếu theo sàn giao dịch
        
        Args:
            exchange: Mã sàn (HOSE, HNX, UPCOM)
            
        Returns:
            pd.DataFrame: Danh sách cổ phiếu theo sàn
        """
        try:
            # Chuẩn hóa và mapping tên sàn
            exchange_clean = exchange.strip().upper()
            
            # Mapping tên sàn: HOSE <-> HSX (HSX chính là HOSE)
            if exchange_clean == 'HOSE':
                exchange_clean = 'HSX'
            elif exchange_clean == 'HSX':
                exchange_clean = 'HSX'
            
            # Filter chỉ cổ phiếu chuẩn: 3 ký tự chữ cái
            query = '''
                SELECT se.ticker, s.organ_name, se.exchange, se.id, se.type
                FROM stock_exchange se
                LEFT JOIN stocks s ON se.ticker = s.ticker
                WHERE UPPER(TRIM(se.exchange)) = ?
                  AND LENGTH(se.ticker) = 3
                  AND se.ticker GLOB '[A-Z][A-Z][A-Z]'
                ORDER BY se.ticker
            '''
            return pd.read_sql_query(query, self.conn, params=(exchange_clean,))
        except Exception as e:
            logger.error(f"Lỗi lấy cổ phiếu theo sàn {exchange}: {e}")
            return pd.DataFrame()
    
    def get_stocks_by_index(self, index_code: str) -> pd.DataFrame:
        """
        Lấy cổ phiếu theo chỉ số
        
        Args:
            index_code: Mã chỉ số (VN30, VN100, HNX30, v.v.)
            
        Returns:
            pd.DataFrame: Danh sách cổ phiếu theo chỉ số
        """
        try:
            query = '''
                SELECT s.*, si.index_code, i.index_name, i.group_name
                FROM stocks s
                JOIN stock_index si ON s.ticker = si.ticker
                LEFT JOIN indices i ON si.index_code = i.index_code
                WHERE si.index_code = ?
                ORDER BY s.ticker
            '''
            return pd.read_sql_query(query, self.conn, params=(index_code,))
        except Exception as e:
            logger.error(f"Lỗi lấy cổ phiếu theo chỉ số {index_code}: {e}")
            return pd.DataFrame()
    
    def get_stocks_by_industry(self, icb_code: str = None, industry_name: str = None) -> pd.DataFrame:
        """
        Lấy cổ phiếu theo ngành
        
        Args:
            icb_code: Mã ngành ICB
            industry_name: Tên ngành
            
        Returns:
            pd.DataFrame: Danh sách cổ phiếu theo ngành
        """
        try:
            if icb_code:
                query = '''
                    SELECT s.*, si.icb_code, si.icb_name3, si.icb_name4
                    FROM stocks s
                    JOIN stock_industry si ON s.ticker = si.ticker
                    WHERE si.icb_code = ?
                    ORDER BY s.ticker
                '''
                return pd.read_sql_query(query, self.conn, params=(icb_code,))
            elif industry_name:
                query = '''
                    SELECT s.*, si.icb_code, si.icb_name3, si.icb_name4
                    FROM stocks s
                    JOIN stock_industry si ON s.ticker = si.ticker
                    WHERE si.icb_name3 LIKE ? OR si.icb_name4 LIKE ?
                    ORDER BY s.ticker
                '''
                pattern = f"%{industry_name}%"
                return pd.read_sql_query(query, self.conn, params=(pattern, pattern))
            else:
                logger.warning("Cần cung cấp icb_code hoặc industry_name")
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Lỗi lấy cổ phiếu theo ngành: {e}")
            return pd.DataFrame()
    
    def get_stock_info(self, ticker: str) -> Dict:
        """
        Lấy thông tin chi tiết một cổ phiếu
        
        Args:
            ticker: Mã cổ phiếu
            
        Returns:
            Dict: Thông tin chi tiết cổ phiếu
        """
        try:
            # Lấy thông tin cơ bản
            query = '''
                SELECT s.*, 
                       GROUP_CONCAT(DISTINCT se.exchange) as exchanges,
                       GROUP_CONCAT(DISTINCT si.index_code) as indices,
                       si.icb_code, si.icb_name3, si.icb_name4
                FROM stocks s
                LEFT JOIN stock_exchange se ON s.ticker = se.ticker
                LEFT JOIN stock_index si ON s.ticker = si.ticker
                LEFT JOIN stock_industry sind ON s.ticker = sind.ticker
                WHERE s.ticker = ?
                GROUP BY s.ticker
            '''
            result = pd.read_sql_query(query, self.conn, params=(ticker,))
            
            if result.empty:
                return {}
            
            return result.iloc[0].to_dict()
            
        except Exception as e:
            logger.error(f"Lỗi lấy thông tin cổ phiếu {ticker}: {e}")
            return {}
    
    def get_all_exchanges(self) -> pd.DataFrame:
        """
        Lấy tất cả sàn giao dịch
        
        Returns:
            pd.DataFrame: Danh sách sàn giao dịch
        """
        try:
            query = '''
                SELECT
                    e.*,
                    COUNT(se.ticker) as stock_count
                FROM exchanges e
                LEFT JOIN stock_exchange se ON e.exchange = se.exchange
                GROUP BY e.exchange
                ORDER BY e.exchange
            '''
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách sàn: {e}")
            return pd.DataFrame()
    
    def get_all_indices(self) -> pd.DataFrame:
        """
        Lấy tất cả chỉ số
        
        Returns:
            pd.DataFrame: Danh sách chỉ số
        """
        try:
            query = '''
                SELECT i.*, COUNT(si.ticker) as stock_count
                FROM indices i
                LEFT JOIN stock_index si ON i.index_code = si.index_code
                GROUP BY i.index_code
                ORDER BY i.group_name, i.index_code
            '''
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách chỉ số: {e}")
            return pd.DataFrame()
    
    def get_indices_by_group(self, group_name: str) -> pd.DataFrame:
        """
        Lấy chỉ số theo nhóm
        
        Args:
            group_name: Tên nhóm (HOSE Indices, Sector Indices, v.v.)
            
        Returns:
            pd.DataFrame: Danh sách chỉ số theo nhóm
        """
        try:
            query = '''
                SELECT i.*, COUNT(si.ticker) as stock_count
                FROM indices i
                LEFT JOIN stock_index si ON i.index_code = si.index_code
                WHERE i.group_name = ?
                GROUP BY i.index_code
                ORDER BY i.index_code
            '''
            return pd.read_sql_query(query, self.conn, params=(group_name,))
        except Exception as e:
            logger.error(f"Lỗi lấy chỉ số theo nhóm {group_name}: {e}")
            return pd.DataFrame()
    
    def get_all_industries(self) -> pd.DataFrame:
        """
        Lấy tất cả ngành
        
        Returns:
            pd.DataFrame: Danh sách ngành
        """
        try:
            query = '''
                SELECT i.*, COUNT(si.ticker) as stock_count
                FROM industries i
                LEFT JOIN stock_industry si ON i.icb_code = si.icb_code
                GROUP BY i.icb_code
                ORDER BY i.level, i.icb_name
            '''
            return pd.read_sql_query(query, self.conn)
        except Exception as e:
            logger.error(f"Lỗi lấy danh sách ngành: {e}")
            return pd.DataFrame()
    
    def search_stocks(self, keyword: str, search_type: str = 'all') -> pd.DataFrame:
        """
        Tìm kiếm cổ phiếu
        
        Args:
            keyword: Từ khóa tìm kiếm
            search_type: Loại tìm kiếm ('ticker', 'name', 'all')
            
        Returns:
            pd.DataFrame: Kết quả tìm kiếm
        """
        try:
            if search_type == 'ticker':
                query = '''
                    SELECT s.*, GROUP_CONCAT(DISTINCT se.exchange) as exchanges
                    FROM stocks s
                    LEFT JOIN stock_exchange se ON s.ticker = se.ticker
                    WHERE s.ticker LIKE ?
                    GROUP BY s.ticker
                    ORDER BY s.ticker
                '''
                pattern = f"%{keyword.upper()}%"
                return pd.read_sql_query(query, self.conn, params=(pattern,))
                
            elif search_type == 'name':
                query = '''
                    SELECT s.*, GROUP_CONCAT(DISTINCT se.exchange) as exchanges
                    FROM stocks s
                    LEFT JOIN stock_exchange se ON s.ticker = se.ticker
                    WHERE s.organ_name LIKE ? OR s.organ_short_name LIKE ?
                    GROUP BY s.ticker
                    ORDER BY s.ticker
                '''
                pattern = f"%{keyword}%"
                return pd.read_sql_query(query, self.conn, params=(pattern, pattern))
                
            else:  # search_type == 'all'
                query = '''
                    SELECT s.*, GROUP_CONCAT(DISTINCT se.exchange) as exchanges
                    FROM stocks s
                    LEFT JOIN stock_exchange se ON s.ticker = se.ticker
                    WHERE s.ticker LIKE ? 
                       OR s.organ_name LIKE ? 
                       OR s.organ_short_name LIKE ?
                    GROUP BY s.ticker
                    ORDER BY s.ticker
                '''
                pattern = f"%{keyword}%"
                ticker_pattern = f"%{keyword.upper()}%"
                return pd.read_sql_query(query, self.conn, params=(ticker_pattern, pattern, pattern))
                
        except Exception as e:
            logger.error(f"Lỗi tìm kiếm cổ phiếu: {e}")
            return pd.DataFrame()
    
    def get_stock_statistics(self) -> Dict:
        """
        Lấy thống kê về cổ phiếu
        
        Returns:
            Dict: Thống kê cổ phiếu
        """
        try:
            stats = {}
            
            # Tổng số cổ phiếu
            result = self.conn.execute("SELECT COUNT(*) as count FROM stocks").fetchone()
            stats['total_stocks'] = result['count'] if result else 0
            
            # Số cổ phiếu theo sàn (mapping HSX -> HOSE cho hiển thị, filter cổ phiếu chuẩn)
            query = '''
                SELECT
                    CASE
                        WHEN UPPER(TRIM(se.exchange)) = 'HSX' THEN 'HOSE'
                        ELSE UPPER(TRIM(se.exchange))
                    END as exchange,
                    COUNT(DISTINCT se.ticker) as count
                FROM stock_exchange se
                LEFT JOIN stocks s ON se.ticker = s.ticker
                WHERE LENGTH(se.ticker) = 3
                  AND se.ticker GLOB '[A-Z][A-Z][A-Z]'
                GROUP BY
                    CASE
                        WHEN UPPER(TRIM(se.exchange)) = 'HSX' THEN 'HOSE'
                        ELSE UPPER(TRIM(se.exchange))
                    END
                ORDER BY count DESC
            '''
            df = pd.read_sql_query(query, self.conn)
            stats['by_exchange'] = df.set_index('exchange')['count'].to_dict()
            
            # Số cổ phiếu theo chỉ số
            query = '''
                SELECT si.index_code, COUNT(si.ticker) as count
                FROM stock_index si
                GROUP BY si.index_code
            '''
            df = pd.read_sql_query(query, self.conn)
            stats['by_index'] = df.set_index('index_code')['count'].to_dict()
            
            # Số cổ phiếu theo ngành
            query = '''
                SELECT si.icb_name3, COUNT(DISTINCT si.ticker) as count
                FROM stock_industry si
                WHERE si.icb_name3 IS NOT NULL
                GROUP BY si.icb_name3
                ORDER BY count DESC
                LIMIT 10
            '''
            df = pd.read_sql_query(query, self.conn)
            stats['top_industries'] = df.set_index('icb_name3')['count'].to_dict()
            
            return stats

        except Exception as e:
            logger.error(f"Lỗi lấy thống kê cổ phiếu: {e}")
            return {}

    def get_listed_stocks(self) -> pd.DataFrame:
        """
        Lấy danh sách tất cả cổ phiếu đang niêm yết

        Returns:
            pd.DataFrame: Danh sách cổ phiếu đang niêm yết với các cột ticker, organ_name
        """
        try:
            logger.info("Đang lấy danh sách cổ phiếu đang niêm yết...")

            # Lấy các cổ phiếu có trong bảng stock_exchange
            # Note: Database chỉ chứa listed stocks (delisted đã bị bỏ qua)
            query = '''
                SELECT DISTINCT
                    s.ticker,
                    s.organ_name
                FROM stocks s
                ORDER BY s.ticker
            '''

            df = pd.read_sql_query(query, self.conn)

            if df.empty:
                logger.warning("Không tìm thấy cổ phiếu đang niêm yết nào")
            else:
                logger.info(f"Đã tìm thấy {len(df)} cổ phiếu đang niêm yết")

            return df

        except Exception as e:
            logger.error(f"Lỗi lấy danh sách cổ phiếu đang niêm yết: {e}")
            return pd.DataFrame()