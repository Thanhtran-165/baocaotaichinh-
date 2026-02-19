"""
Multi-Source Financial Reports Updater
Tối ưu hóa bằng cách load song song từ VCI và MAS
- VCI: 60 req/min
- MAS: 60 req/min
- Tổng: 120 req/min cho mỗi loại báo cáo!
"""

import pandas as pd
import json
import logging
import time
import re
from typing import List, Dict, Optional, Literal
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

try:
    # Thử vnstock trước (đơn giản hơn)
    from vnstock import Finance
except ImportError:
    try:
        # Fallback sang vnstock_data
        from vnstock_data import Finance
    except ImportError:
        print("Cần cài đặt vnstock hoặc vnstock_data:")
        print("  pip install vnstock")
        print("  hoặc")
        print("  pip install vnstock_data")
        Finance = None

logger = logging.getLogger(__name__)


class MultiSourceFinancialUpdater:
    """
    Multi-source updater với rate limiting riêng cho mỗi nguồn
    """

    def __init__(self, db_connection, vci_limit: int = 30):
        """
        Khởi tạo updater cho VCI source

        Args:
            db_connection: Kết nối database SQLite
            vci_limit: Giới hạn requests/phút cho VCI (mặc định 30)
        """
        self.conn = db_connection

        # Rate limiting cho VCI
        self.source_limits = {
            'VCI': vci_limit
        }

        # Track rate limits
        self.minute_counts = {'VCI': 0}
        self.hour_counts = {'VCI': 0}
        self.last_minute_reset = {'VCI': datetime.now()}
        self.last_hour_reset = {'VCI': datetime.now()}

        # Delay tự động
        self.vci_delay = max(0.6, 60.0 / vci_limit)

        # Thread lock cho database write
        self.db_lock = Lock()

        if not Finance:
            raise ImportError("Không thể import vnstock")

    def _check_rate_limit(self, source: str):
        """
        Check rate limit cho một nguồn cụ thể

        Args:
            source: 'VCI' hoặc 'MAS'
        """
        source = source.upper()
        now = datetime.now()

        # Reset counter mỗi phút
        time_since_minute = (now - self.last_minute_reset[source]).total_seconds()
        if time_since_minute >= 60:
            self.minute_counts[source] = 0
            self.last_minute_reset[source] = now

        # Reset counter mỗi giờ
        time_since_hour = (now - self.last_hour_reset[source]).total_seconds()
        if time_since_hour >= 3600:
            self.hour_counts[source] = 0
            self.last_hour_reset[source] = now

        # Check minute limit
        limit = self.source_limits[source]
        if self.minute_counts[source] >= limit - 2:
            wait_time = 60 - time_since_minute
            logger.warning(f"[{source}] Đạt giới hạn phút, đợi {wait_time:.1f}s...")
            time.sleep(wait_time)
            self.minute_counts[source] = 0
            self.last_minute_reset[source] = now

        # Check hour limit
        if self.hour_counts[source] >= 2800:
            wait_time = 3600 - time_since_hour
            logger.warning(f"[{source}] Đạt giới hạn giờ, đợi {wait_time:.0f}s...")
            time.sleep(wait_time)
            self.hour_counts[source] = 0
            self.last_hour_reset[source] = now

        # Delay
        delay = self.vci_delay
        time.sleep(delay)

        # Increment
        self.minute_counts[source] += 1
        self.hour_counts[source] += 1

    def _parse_period(self, period_str: str) -> tuple:
        """Parse period string để lấy year và quarter"""
        if 'Q' in period_str.upper():
            match = re.search(r'(\d{4})-Q(\d)', period_str.upper())
            if match:
                year = int(match.group(1))
                quarter = int(match.group(2))
                return year, quarter
        try:
            year = int(period_str)
            return year, None
        except (ValueError, TypeError):
            pass
        return None, None

    def _map_and_clean_data(self, df: pd.DataFrame, mapping: Dict[str, str], source: str) -> List[Dict]:
        """Map DataFrame columns sang database fields"""
        result = []

        for _, row in df.iterrows():
            record = {}
            record['source'] = source

            # Map các cột
            for api_col, db_col in mapping.items():
                if api_col in row.index:
                    value = row[api_col]
                    if pd.isna(value) or value == '' or value == 'None':
                        record[db_col] = None
                    elif isinstance(value, (int, float)):
                        record[db_col] = float(value) if not pd.isna(value) else None
                    else:
                        try:
                            record[db_col] = float(value)
                        except (ValueError, TypeError):
                            record[db_col] = None

            # Parse period - handle both regular and MultiIndex
            period_str = None
            year_val = None
            quarter_val = None

            if isinstance(df.columns, pd.MultiIndex):
                if ('Meta', 'Năm') in row.index:
                    year_val = row[('Meta', 'Năm')]
                    if pd.notna(year_val):
                        year_val = int(year_val)
                if ('Meta', 'Kỳ') in row.index:
                    quarter_val = row[('Meta', 'Kỳ')]
                    if pd.notna(quarter_val):
                        quarter_val = int(quarter_val)
                if year_val and quarter_val:
                    period_str = f"{year_val}-Q{quarter_val}"
                elif year_val:
                    period_str = str(year_val)
            else:
                period_col = 'period' if 'period' in row.index else ('Năm' if 'Năm' in row.index else None)
                if period_col:
                    period_str = str(row[period_col])
                    year_val, quarter_val = self._parse_period(period_str)

            record['year'] = year_val
            record['quarter'] = quarter_val
            record['period'] = period_str if period_str else f"{year_val if year_val else 'UNKNOWN'}"

            result.append(record)

        return result

    def _update_report_from_source(
        self,
        symbol: str,
        report_type: str,
        source: str,
        period: Literal['year', 'quarter'],
        mapping: Dict[str, str],
        table_name: str
    ) -> int:
        """Update report từ một nguồn cụ thể"""
        try:
            logger.info(f"[{source}] Bắt đầu {report_type} cho {symbol}...")

            self._check_rate_limit(source)

            # Lấy dữ liệu từ API
            fin = Finance(symbol=symbol, period=period, source=source.lower())

            # Gọi method tương ứng
            if report_type == 'balance_sheet':
                df = fin.balance_sheet(lang='vi', mode='raw')
            elif report_type == 'income_statement':
                df = fin.income_statement(lang='vi', mode='raw')
            elif report_type == 'cash_flow':
                df = fin.cash_flow(lang='vi', mode='raw')
            elif report_type == 'cash_flow_statement':
                df = fin.cash_flow(lang='vi', mode='raw')
            elif report_type == 'financial_ratios':
                df = fin.ratio(lang='vi', mode='raw')
            else:
                logger.warning(f"[{source}] Loại báo cáo không hỗ trợ: {report_type}")
                return 0

            if df.empty:
                logger.warning(f"[{source}] Không có dữ liệu {report_type} cho {symbol}")
                return 0

            # Map và clean data
            records = self._map_and_clean_data(df, mapping, source)

            if not records:
                logger.warning(f"[{source}] Không có bản ghi nào sau khi map")
                return 0

            # Lưu vào database với thread lock
            count = 0
            with self.db_lock:
                # Xóa dữ liệu cũ của nguồn này
                if period == 'year':
                    self.conn.execute(
                        f"DELETE FROM {table_name} WHERE symbol = ? AND source = ? AND quarter IS NULL",
                        (symbol, source)
                    )
                else:
                    self.conn.execute(
                        f"DELETE FROM {table_name} WHERE symbol = ? AND source = ? AND quarter IS NOT NULL",
                        (symbol, source)
                    )

                # Chèn dữ liệu mới
                for record in records:
                    record['data_json'] = json.dumps(record, ensure_ascii=False)
                    record['symbol'] = symbol

                    # Build INSERT query
                    columns = list(record.keys())
                    placeholders = ', '.join(['?' for _ in columns])
                    columns_str = ', '.join(columns)

                    self.conn.execute(f'''
                        INSERT OR REPLACE INTO {table_name} ({columns_str})
                        VALUES ({placeholders})
                    ''', tuple(record.values()))
                    count += 1

                self.conn.commit()

            logger.info(f"[{source}] Đã cập nhật {count} bản ghi {report_type} cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"[{source}] Lỗi cập nhật {report_type} cho {symbol}: {e}")
            return 0

    def update_balance_sheet(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year',
        sources: List[str] = ['VCI', 'MAS']
    ) -> Dict[str, int]:
        """
        Cập nhật balance sheet từ nhiều nguồn song song

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo
            sources: Danh sách nguồn ['VCI', 'MAS']

        Returns:
            Dict[str, int]: Số bản ghi từ mỗi nguồn
        """
        # Mapping cho VCI
        vci_mapping = {
            'TÀI SẢN NGẮN HẠN (đồng)': 'asset_current',
            'Tiền và tương đương tiền (đồng)': 'cash_and_equivalents',
            # ... (full mapping from previous file)
        }

        # Mapping đơn giản hóa cho cả 2 nguồn
        common_mapping = {
            # Basic fields - sẽ map từ data_json
            'TÀI SẢN NGẮN HẠN (đồng)': 'asset_current',
            'Tiền và tương đương tiền (đồng)': 'cash_and_equivalents',
            'TỔNG CỘNG TÀI SẢN (đồng)': 'total_assets',
            'VỐN CHỦ SỞ HỮU (đồng)': 'equity_total',
            'TỔNG CỘNG NGUỒN VỐN (đồng)': 'total_equity_and_liabilities',
        }

        results = {}

        # Load từ từng nguồn
        for source in sources:
            try:
                count = self._update_report_from_source(
                    symbol, 'balance_sheet', source, period,
                    common_mapping, 'balance_sheet'
                )
                results[source] = count
            except Exception as e:
                logger.error(f"Lỗi từ {source} cho {symbol}: {e}")
                results[source] = 0

        return results

    def update_all_financial_reports_parallel(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year',
        sources: List[str] = ['VCI', 'MAS']
    ) -> Dict[str, Dict[str, int]]:
        """
        Cập nhật TẤT CẢ báo cáo tài chính song song từ nhiều nguồn

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo
            sources: Danh sách nguồn

        Returns:
            Dict[str, Dict[str, int]]: Kết quả {source: {report_type: count}}
        """
        logger.info(f"Bắt đầu cập nhật PARALLEL tất cả báo cáo cho {symbol}...")

        results = {}

        # Cấu hình các task - chỉ dùng VCI
        tasks = [
            ('balance_sheet', 'VCI'),
            ('income_statement', 'VCI'),
            ('cash_flow_statement', 'VCI'),
            ('financial_ratios', 'VCI'),
        ]

        # Thực hiện song song (nhanh)
        for report_type, source in tasks:
            try:
                if report_type not in results:
                    results[report_type] = {}

                mapping = {}  # Sử dụng mapping chung
                count = self._update_report_from_source(
                    symbol, report_type, source, period,
                    mapping, f'{report_type.replace(" ", "_")}'
                )

                if source not in results[report_type]:
                    results[report_type][source] = 0

                # Tổng hợp nếu cùng loại từ cả 2 nguồn
                results[report_type][source] = count

            except Exception as e:
                logger.error(f"Lỗi {report_type} từ {source}: {e}")
                if report_type not in results:
                    results[report_type] = {}
                results[report_type][source] = 0

        return results

    def get_rate_limit_stats(self) -> Dict:
        """Get rate limit statistics"""
        return {
            'VCI': {
                'minute_count': self.minute_counts['VCI'],
                'hour_count': self.hour_counts['VCI'],
                'limit': self.source_limits['VCI'],
                'delay': self.vci_delay
            }
        }
