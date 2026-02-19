"""
Module truy vấn báo cáo tài chính từ database
Cung cấp các phương thức để lấy dữ liệu báo cáo tài chính đã lưu trong database
"""

import pandas as pd
import json
import logging
from typing import List, Dict, Optional, Literal, Union

logger = logging.getLogger(__name__)


class FinancialReportsQuery:
    """
    Class chịu trách nhiệm truy vấn báo cáo tài chính từ database

    Các loại báo cáo:
    - balance_sheet: Bảng cân đối kế toán
    - income_statement: Báo cáo kết quả kinh doanh
    - cash_flow: Báo cáo lưu chuyển tiền tệ
    - financial_ratios: Chỉ số tài chính
    """

    def __init__(self, db_connection):
        """
        Khởi tạo query manager

        Args:
            db_connection: Kết nối database SQLite
        """
        self.conn = db_connection

    def get_balance_sheet(
        self,
        symbol: str,
        year: Optional[int] = None,
        quarter: Optional[int] = None,
        period: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Lấy bảng cân đối kế toán

        Args:
            symbol: Mã cổ phiếu
            year: Năm báo cáo (None = lấy tất cả)
            quarter: Quý báo cáo (None = lấy tất cả, bao gồm cả năm và quý)
            period: Period string để filter

        Returns:
            pd.DataFrame: Dữ liệu bảng cân đối kế toán
        """
        try:
            query = "SELECT * FROM balance_sheet WHERE symbol = ?"
            params = [symbol]

            if year is not None:
                query += " AND year = ?"
                params.append(year)

            if quarter is not None:
                query += " AND quarter = ?"
                params.append(quarter)

            if period is not None:
                query += " AND period = ?"
                params.append(period)

            query += " ORDER BY year DESC, quarter DESC"

            df = pd.read_sql_query(query, self.conn, params=params)

            # Parse JSON nếu cần
            if 'data_json' in df.columns and not df.empty:
                try:
                    df['data_dict'] = df['data_json'].apply(lambda x: json.loads(x) if x else {})
                except:
                    df['data_dict'] = {}

            return df

        except Exception as e:
            logger.error(f"Lỗi lấy bảng cân đối kế toán cho {symbol}: {e}")
            return pd.DataFrame()

    def get_income_statement(
        self,
        symbol: str,
        year: Optional[int] = None,
        quarter: Optional[int] = None,
        period: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Lấy báo cáo kết quả kinh doanh

        Args:
            symbol: Mã cổ phiếu
            year: Năm báo cáo (None = lấy tất cả)
            quarter: Quý báo cáo (None = lấy tất cả)
            period: Period string để filter

        Returns:
            pd.DataFrame: Dữ liệu báo cáo kết quả kinh doanh
        """
        try:
            query = "SELECT * FROM income_statement WHERE symbol = ?"
            params = [symbol]

            if year is not None:
                query += " AND year = ?"
                params.append(year)

            if quarter is not None:
                query += " AND quarter = ?"
                params.append(quarter)

            if period is not None:
                query += " AND period = ?"
                params.append(period)

            query += " ORDER BY year DESC, quarter DESC"

            df = pd.read_sql_query(query, self.conn, params=params)

            # Parse JSON nếu cần
            if 'data_json' in df.columns and not df.empty:
                try:
                    df['data_dict'] = df['data_json'].apply(lambda x: json.loads(x) if x else {})
                except:
                    df['data_dict'] = {}

            return df

        except Exception as e:
            logger.error(f"Lỗi lấy báo cáo kết quả kinh doanh cho {symbol}: {e}")
            return pd.DataFrame()

    def get_cash_flow_statement(
        self,
        symbol: str,
        year: Optional[int] = None,
        quarter: Optional[int] = None,
        period: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Lấy báo cáo lưu chuyển tiền tệ

        Args:
            symbol: Mã cổ phiếu
            year: Năm báo cáo (None = lấy tất cả)
            quarter: Quý báo cáo (None = lấy tất cả)
            period: Period string để filter

        Returns:
            pd.DataFrame: Dữ liệu báo cáo lưu chuyển tiền tệ
        """
        try:
            query = "SELECT * FROM cash_flow_statement WHERE symbol = ?"
            params = [symbol]

            if year is not None:
                query += " AND year = ?"
                params.append(year)

            if quarter is not None:
                query += " AND quarter = ?"
                params.append(quarter)

            if period is not None:
                query += " AND period = ?"
                params.append(period)

            query += " ORDER BY year DESC, quarter DESC"

            df = pd.read_sql_query(query, self.conn, params=params)

            # Parse JSON nếu cần
            if 'data_json' in df.columns and not df.empty:
                try:
                    df['data_dict'] = df['data_json'].apply(lambda x: json.loads(x) if x else {})
                except:
                    df['data_dict'] = {}

            return df

        except Exception as e:
            logger.error(f"Lỗi lấy báo cáo lưu chuyển tiền tệ cho {symbol}: {e}")
            return pd.DataFrame()

    def get_financial_ratios(
        self,
        symbol: str,
        year: Optional[int] = None,
        quarter: Optional[int] = None,
        period: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Lấy chỉ số tài chính

        Args:
            symbol: Mã cổ phiếu
            year: Năm báo cáo (None = lấy tất cả)
            quarter: Quý báo cáo (None = lấy tất cả)
            period: Period string để filter

        Returns:
            pd.DataFrame: Dữ liệu chỉ số tài chính
        """
        try:
            query = "SELECT * FROM financial_ratios WHERE symbol = ?"
            params = [symbol]

            if year is not None:
                query += " AND year = ?"
                params.append(year)

            if quarter is not None:
                query += " AND quarter = ?"
                params.append(quarter)

            if period is not None:
                query += " AND period = ?"
                params.append(period)

            query += " ORDER BY year DESC, quarter DESC"

            df = pd.read_sql_query(query, self.conn, params=params)

            # Parse JSON nếu cần
            if 'data_json' in df.columns and not df.empty:
                try:
                    df['data_dict'] = df['data_json'].apply(lambda x: json.loads(x) if x else {})
                except:
                    df['data_dict'] = {}

            return df

        except Exception as e:
            logger.error(f"Lỗi lấy chỉ số tài chính cho {symbol}: {e}")
            return pd.DataFrame()

    def get_all_financial_reports(
        self,
        symbol: str,
        year: Optional[int] = None,
        quarter: Optional[int] = None,
        period: Optional[str] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Lấy tất cả báo cáo tài chính cho một mã cổ phiếu

        Args:
            symbol: Mã cổ phiếu
            year: Năm báo cáo (None = lấy tất cả)
            quarter: Quý báo cáo (None = lấy tất cả)
            period: Period string để filter

        Returns:
            Dict[str, pd.DataFrame]: Dictionary với các báo cáo
        """
        return {
            'balance_sheet': self.get_balance_sheet(symbol, year, quarter, period),
            'income_statement': self.get_income_statement(symbol, year, quarter, period),
            'cash_flow': self.get_cash_flow_statement(symbol, year, quarter, period),
            'financial_ratios': self.get_financial_ratios(symbol, year, quarter, period)
        }

    def get_latest_balance_sheet(self, symbol: str) -> pd.DataFrame:
        """
        Lấy bảng cân đối kế toán gần nhất

        Args:
            symbol: Mã cổ phiếu

        Returns:
            pd.DataFrame: Dữ liệu bảng cân đối kế toán gần nhất
        """
        df = self.get_balance_sheet(symbol)
        return df.head(1) if not df.empty else pd.DataFrame()

    def get_latest_income_statement(self, symbol: str) -> pd.DataFrame:
        """
        Lấy báo cáo kết quả kinh doanh gần nhất

        Args:
            symbol: Mã cổ phiếu

        Returns:
            pd.DataFrame: Dữ liệu báo cáo kết quả kinh doanh gần nhất
        """
        df = self.get_income_statement(symbol)
        return df.head(1) if not df.empty else pd.DataFrame()

    def get_latest_cash_flow(self, symbol: str) -> pd.DataFrame:
        """
        Lấy báo cáo lưu chuyển tiền tệ gần nhất

        Args:
            symbol: Mã cổ phiếu

        Returns:
            pd.DataFrame: Dữ liệu báo cáo lưu chuyển tiền tệ gần nhất
        """
        df = self.get_cash_flow_statement(symbol)
        return df.head(1) if not df.empty else pd.DataFrame()

    def get_latest_ratios(self, symbol: str) -> pd.DataFrame:
        """
        Lấy chỉ số tài chính gần nhất

        Args:
            symbol: Mã cổ phiếu

        Returns:
            pd.DataFrame: Dữ liệu chỉ số tài chính gần nhất
        """
        df = self.get_financial_ratios(symbol)
        return df.head(1) if not df.empty else pd.DataFrame()

    def get_yearly_reports(
        self,
        symbol: str,
        years: int = 5
    ) -> Dict[str, pd.DataFrame]:
        """
        Lấy báo cáo tài chính theo năm cho một số năm gần nhất

        Args:
            symbol: Mã cổ phiếu
            years: Số năm cần lấy

        Returns:
            Dict[str, pd.DataFrame]: Dictionary với các báo cáo
        """
        return {
            'balance_sheet': self.get_balance_sheet(symbol, quarter=None),
            'income_statement': self.get_income_statement(symbol, quarter=None),
            'cash_flow': self.get_cash_flow_statement(symbol, quarter=None),
            'financial_ratios': self.get_financial_ratios(symbol, quarter=None)
        }

    def get_quarterly_reports(
        self,
        symbol: str,
        quarters: int = 8
    ) -> Dict[str, pd.DataFrame]:
        """
        Lấy báo cáo tài chính theo quý cho một số quý gần nhất

        Args:
            symbol: Mã cổ phiếu
            quarters: Số quý cần lấy

        Returns:
            Dict[str, pd.DataFrame]: Dictionary với các báo cáo
        """
        return {
            'balance_sheet': self.get_balance_sheet(symbol).head(quarters),
            'income_statement': self.get_income_statement(symbol).head(quarters),
            'cash_flow': self.get_cash_flow_statement(symbol).head(quarters),
            'financial_ratios': self.get_financial_ratios(symbol).head(quarters)
        }

    def compare_companies_by_ratio(
        self,
        symbols: List[str],
        ratio_column: str = 'roe',
        limit: int = 1
    ) -> pd.DataFrame:
        """
        So sánh các công ty theo chỉ số tài chính

        Args:
            symbols: Danh sách mã cổ phiếu
            ratio_column: Tên cột chỉ số cần so sánh
            limit: Số bản ghi gần nhất cần lấy

        Returns:
            pd.DataFrame: Dữ liệu so sánh
        """
        try:
            all_data = []

            for symbol in symbols:
                df = self.get_financial_ratios(symbol)
                if not df.empty and ratio_column in df.columns:
                    df_latest = df.head(limit)
                    df_latest['symbol'] = symbol
                    all_data.append(df_latest)

            if not all_data:
                return pd.DataFrame()

            result = pd.concat(all_data, ignore_index=True)
            return result[['symbol', 'year', 'quarter', ratio_column]]

        except Exception as e:
            logger.error(f"Lỗi so sánh công ty: {e}")
            return pd.DataFrame()

    def get_financial_summary(
        self,
        symbol: str
    ) -> Dict:
        """
        Lấy tóm tắt thông tin tài chính của một công ty

        Args:
            symbol: Mã cổ phiếu

        Returns:
            Dict: Tóm tắt thông tin tài chính
        """
        try:
            summary = {}

            # Lấy báo cáo gần nhất
            latest_income = self.get_latest_income_statement(symbol)
            if not latest_income.empty:
                summary['latest_revenue'] = latest_income.iloc[0].get('revenue')
                summary['latest_net_profit'] = latest_income.iloc[0].get('net_profit_parent_company')
                summary['latest_eps'] = latest_income.iloc[0].get('eps')
                summary['income_year'] = latest_income.iloc[0].get('year')
                summary['income_quarter'] = latest_income.iloc[0].get('quarter')

            latest_balance = self.get_latest_balance_sheet(symbol)
            if not latest_balance.empty:
                summary['latest_total_assets'] = latest_balance.iloc[0].get('total_assets')
                summary['latest_equity'] = latest_balance.iloc[0].get('equity_total')
                summary['balance_year'] = latest_balance.iloc[0].get('year')
                summary['balance_quarter'] = latest_balance.iloc[0].get('quarter')

            latest_ratios = self.get_latest_ratios(symbol)
            if not latest_ratios.empty:
                summary['latest_pe'] = latest_ratios.iloc[0].get('price_to_earnings')
                summary['latest_pb'] = latest_ratios.iloc[0].get('price_to_book')
                summary['latest_roe'] = latest_ratios.iloc[0].get('roe')
                summary['latest_roa'] = latest_ratios.iloc[0].get('roa')
                summary['ratios_year'] = latest_ratios.iloc[0].get('year')
                summary['ratios_quarter'] = latest_ratios.iloc[0].get('quarter')

            return summary

        except Exception as e:
            logger.error(f"Lỗi lấy tóm tắt tài chính cho {symbol}: {e}")
            return {}

    def get_companies_with_high_roe(
        self,
        min_roe: float = 15.0,
        limit: int = 20
    ) -> pd.DataFrame:
        """
        Lấy danh sách công ty có ROE cao

        Args:
            min_roe: ROE tối thiểu
            limit: Số kết quả tối đa

        Returns:
            pd.DataFrame: Danh sách công ty
        """
        try:
            query = '''
                SELECT DISTINCT symbol, year, quarter, roe, eps_vnd, bvps_vnd, price_to_book
                FROM financial_ratios
                WHERE roe >= ? AND roe IS NOT NULL
                ORDER BY roe DESC
                LIMIT ?
            '''
            df = pd.read_sql_query(query, self.conn, params=(min_roe, limit))
            return df

        except Exception as e:
            logger.error(f"Lỗi lấy danh sách công ty ROE cao: {e}")
            return pd.DataFrame()

    def get_update_statistics(self) -> Dict:
        """
        Lấy thống kê về dữ liệu báo cáo tài chính

        Returns:
            Dict: Thống kê dữ liệu
        """
        try:
            stats = {}

            # Đếm số bản ghi trong mỗi bảng
            stats['balance_sheet_count'] = pd.read_sql_query(
                "SELECT COUNT(*) as count FROM balance_sheet", self.conn
            ).iloc[0]['count']

            stats['income_statement_count'] = pd.read_sql_query(
                "SELECT COUNT(*) as count FROM income_statement", self.conn
            ).iloc[0]['count']

            stats['cash_flow_count'] = pd.read_sql_query(
                "SELECT COUNT(*) as count FROM cash_flow_statement", self.conn
            ).iloc[0]['count']

            stats['ratios_count'] = pd.read_sql_query(
                "SELECT COUNT(*) as count FROM financial_ratios", self.conn
            ).iloc[0]['count']

            # Số công ty có dữ liệu
            stats['companies_with_balance_sheet'] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT symbol) as count FROM balance_sheet", self.conn
            ).iloc[0]['count']

            stats['companies_with_income'] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT symbol) as count FROM income_statement", self.conn
            ).iloc[0]['count']

            stats['companies_with_cash_flow'] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT symbol) as count FROM cash_flow_statement", self.conn
            ).iloc[0]['count']

            stats['companies_with_ratios'] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT symbol) as count FROM financial_ratios", self.conn
            ).iloc[0]['count']

            # Năm gần nhất có dữ liệu
            latest_year = pd.read_sql_query(
                "SELECT MAX(year) as year FROM balance_sheet", self.conn
            ).iloc[0]['year']
            stats['latest_year'] = latest_year

            return stats

        except Exception as e:
            logger.error(f"Lỗi lấy thống kê báo cáo tài chính: {e}")
            return {}

    def export_financial_reports(
        self,
        symbol: str,
        file_path: str,
        report_type: str = 'all',
        format: str = 'excel'
    ) -> bool:
        """
        Xuất báo cáo tài chính ra file

        Args:
            symbol: Mã cổ phiếu
            file_path: Đường dẫn file output
            report_type: Loại báo cáo ('all', 'balance_sheet', 'income_statement', 'cash_flow', 'ratios')
            format: Định dạng file ('excel' hoặc 'csv')

        Returns:
            bool: True nếu thành công
        """
        try:
            if report_type == 'all':
                reports = self.get_all_financial_reports(symbol)

                if format == 'excel':
                    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                        for report_name, df in reports.items():
                            if not df.empty:
                                df.to_excel(writer, sheet_name=report_name, index=False)
                else:
                    # CSV - export each report separately
                    base_path = file_path.rsplit('.', 1)[0]
                    for report_name, df in reports.items():
                        if not df.empty:
                            report_path = f"{base_path}_{report_name}.csv"
                            df.to_csv(report_path, index=False)
            else:
                if report_type == 'balance_sheet':
                    df = self.get_balance_sheet(symbol)
                elif report_type == 'income_statement':
                    df = self.get_income_statement(symbol)
                elif report_type == 'cash_flow':
                    df = self.get_cash_flow_statement(symbol)
                elif report_type == 'ratios':
                    df = self.get_financial_ratios(symbol)
                else:
                    logger.error(f"Loại báo cáo không hợp lệ: {report_type}")
                    return False

                if df.empty:
                    logger.warning(f"Không có dữ liệu cho {symbol} - {report_type}")
                    return False

                if format == 'excel':
                    df.to_excel(file_path, index=False)
                else:
                    df.to_csv(file_path, index=False)

            logger.info(f"Đã xuất báo cáo tài chính cho {symbol} tới {file_path}")
            return True

        except Exception as e:
            logger.error(f"Lỗi xuất báo cáo tài chính: {e}")
            return False
