"""
Module cập nhật báo cáo tài chính từ vnstock_data API vào database
- Bảng cân đối kế toán (Balance Sheet)
- Báo cáo kết quả kinh doanh (Income Statement)
- Báo cáo lưu chuyển tiền tệ (Cash Flow Statement)
- Chỉ số tài chính (Financial Ratios)
"""

import pandas as pd
import json
import logging
import time
import re
from typing import List, Dict, Optional, Literal
from datetime import datetime
from pathlib import Path

try:
    # CÁCH 1: Dùng vnstock 3.x trực tiếp (Đơn giản nhất - không bị lỗi dependency)
    from vnstock import Finance
    print("✅ Đang sử dụng vnstock 3.x (Direct - Simple & Stable)")
except ImportError as e:
    print(f"❌ Lỗi import vnstock: {e}")
    print("\n💡 Gợi ý:")
    print("1. Cài đặt vnstock: pip install vnstock")
    print("2. Hoặc: pip install --upgrade vnstock")
    Finance = None

# Setup logging to both file and console
logger = logging.getLogger(__name__)

# Tạo logs directory nếu chưa có (luôn đặt ở project root)
log_dir = Path(__file__).resolve().parents[1] / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

# Setup file handler
log_file = log_dir / "financial_update.log"
file_handler = logging.FileHandler(log_file, encoding='utf-8')
file_handler.setLevel(logging.INFO)
file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(file_formatter)

# Setup console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter('%(levelname)s: %(message)s')
console_handler.setFormatter(console_formatter)

# Configure logger
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.addHandler(console_handler)


class FinancialReportsUpdater:
    """
    Class chịu trách nhiệm cập nhật báo cáo tài chính từ vnstock_data API

    Các loại báo cáo:
    - balance_sheet: Bảng cân đối kế toán
    - income_statement: Báo cáo kết quả kinh doanh
    - cash_flow: Báo cáo lưu chuyển tiền tệ
    - ratio: Chỉ số tài chính
    """

    # Mapping tên cột từ VCI sang database
    # Updated 2026-02-14: Support both English (show_table=True) and Vietnamese (lang='vi')
    BALANCE_SHEET_MAPPING = {
        # === English (show_table=True) ===
        # Current Assets
        'CURRENT ASSETS (Bn. VND)': 'asset_current',
        'Cash and cash equivalents (Bn. VND)': 'cash_and_equivalents',
        'Short-term investments (Bn. VND)': 'short_term_investments',
        'Accounts receivable (Bn. VND)': 'accounts_receivable',
        'Net Inventories': 'inventory',
        'Inventories, Net (Bn. VND)': 'inventory',
        'Other current assets': 'current_assets_other',
        'Prepayments to suppliers (Bn. VND)': 'current_assets_other',
        'Short-term loans receivables (Bn. VND)': 'accounts_receivable',
        # Non-current Assets
        'LONG-TERM ASSETS (Bn. VND)': 'asset_non_current',
        'Long-term loans receivables (Bn. VND)': 'long_term_receivables',
        'Long-term receivables (Bn. VND)': 'long_term_receivables',
        'Long-term trade receivables (Bn. VND)': 'long_term_receivables',
        'Fixed assets (Bn. VND)': 'fixed_assets',
        'Investment in properties': 'fixed_assets',
        'Long-term investments (Bn. VND)': 'long_term_investments',
        'Goodwill': 'non_current_assets_other',
        'Good will (Bn. VND)': 'non_current_assets_other',
        'Other non-current assets': 'non_current_assets_other',
        'Other long-term assets (Bn. VND)': 'non_current_assets_other',
        'Other long-term receivables (Bn. VND)': 'long_term_receivables',
        'Long-term prepayments (Bn. VND)': 'non_current_assets_other',
        # Total Assets
        'TOTAL ASSETS (Bn. VND)': 'total_assets',
        # Liabilities
        'LIABILITIES (Bn. VND)': 'liabilities_total',
        'Current liabilities (Bn. VND)': 'liabilities_current',
        'Long-term liabilities (Bn. VND)': 'liabilities_non_current',
        # NOTE: Do NOT map liability sub-components to the total columns; it causes
        # academic/semantic corruption (e.g., inflated or deflated current liabilities).
        # Keep only the total rows above.
        # Equity
        "OWNER'S EQUITY(Bn.VND)": 'equity_total',
        'Capital and reserves (Bn. VND)': 'share_capital',
        'Common shares (Bn. VND)': 'share_capital',
        'Paid-in capital (Bn. VND)': 'share_capital',
        'Undistributed earnings (Bn. VND)': 'retained_earnings',
        'Investment and development funds (Bn. VND)': 'equity_other',
        'MINORITY INTERESTS': 'equity_other',
        # Total Resources
        'TOTAL RESOURCES (Bn. VND)': 'total_equity_and_liabilities',

        # === Vietnamese (lang='vi') ===
        # Current Assets
        'TÀI SẢN NGẮN HẠN (đồng)': 'asset_current',
        'Tiền và tương đương tiền (đồng)': 'cash_and_equivalents',
        'Giá trị thuần đầu tư ngắn hạn (đồng)': 'short_term_investments',
        'Các khoản phải thu ngắn hạn (đồng)': 'accounts_receivable',
        'Hàng tồn kho ròng': 'inventory',
        'Hàng tồn kho, ròng (đồng)': 'inventory',
        'Tài sản lưu động khác': 'current_assets_other',
        'Trả trước cho người bán ngắn hạn (đồng)': 'current_assets_other',
        'Phải thu về cho vay ngắn hạn (đồng)': 'accounts_receivable',
        # Non-current Assets
        'TÀI SẢN DÀI HẠN (đồng)': 'asset_non_current',
        'Phải thu về cho vay dài hạn (đồng)': 'long_term_receivables',
        'Phải thu dài hạn (đồng)': 'long_term_receivables',
        'Phải thu dài hạn khác (đồng)': 'long_term_receivables',
        'Tài sản cố định (đồng)': 'fixed_assets',
        'Giá trị ròng tài sản đầu tư': 'fixed_assets',
        'Đầu tư dài hạn (đồng)': 'long_term_investments',
        'Lợi thế thương mại': 'non_current_assets_other',
        'Lợi thế thương mại (đồng)': 'non_current_assets_other',
        'Tài sản dài hạn khác': 'non_current_assets_other',
        'Tài sản dài hạn khác (đồng)': 'non_current_assets_other',
        'Trả trước dài hạn (đồng)': 'non_current_assets_other',
        # Total Assets
        'TỔNG CỘNG TÀI SẢN (đồng)': 'total_assets',
        # Liabilities
        'NỢ PHẢI TRẢ (đồng)': 'liabilities_total',
        'Nợ ngắn hạn (đồng)': 'liabilities_current',
        'Nợ dài hạn (đồng)': 'liabilities_non_current',
        # NOTE: Do NOT map liability sub-components to the total columns; keep totals only.
        # Equity
        'VỐN CHỦ SỞ HỮU (đồng)': 'equity_total',
        'Vốn và các quỹ (đồng)': 'share_capital',
        'Cổ phiếu phổ thông (đồng)': 'share_capital',
        'Vốn góp của chủ sở hữu (đồng)': 'share_capital',
        'Lãi chưa phân phối (đồng)': 'retained_earnings',
        'Quỹ đầu tư và phát triển (đồng)': 'equity_other',
        'LỢI ÍCH CỦA CỔ ĐÔNG THIỂU SỐ': 'equity_other',
        # Total Resources
        'TỔNG CỘNG NGUỒN VỐN (đồng)': 'total_equity_and_liabilities',
    }

    INCOME_STATEMENT_MAPPING = {
        # === English (show_table=True) ===
        # Revenue
        'Revenue (Bn. VND)': 'revenue',
        'Revenue YoY (%)': 'revenue_growth',
        'Sales': 'revenue',
        # NOTE: Do not map deductions into revenue; it can be negative and semantically different.
        'Net Sales': 'net_revenue',
        # Cost & Gross Profit
        'Cost of Sales': 'cost_of_goods_sold',
        'Gross Profit': 'gross_profit',
        # Financial Income/Expense
        'Financial Income': 'financial_income',
        'Financial Expenses': 'financial_expense',
        'Interest Expenses': 'financial_expense',
        'Gain/(loss) from joint ventures': 'financial_income',
        'Net income from associated companies': 'financial_income',
        # Operating Expenses
        'Selling Expenses': 'operating_expenses',
        'General & Admin Expenses': 'operating_expenses',
        'Operating Profit/Loss': 'operating_profit',
        # Other Income
        'Other income': 'other_income',
        'Other Income/Expenses': 'other_income',
        'Net other income/expenses': 'other_income',
        # Profit before/after tax
        'Profit before tax': 'profit_before_tax',
        'Business income tax - current': 'corporate_income_tax',
        'Business income tax - deferred': 'deferred_income_tax',
        'Net Profit For the Year': 'net_profit',
        # Minority & Parent
        'Minority Interest': 'minority_interest',
        'Attributable to parent company': 'net_profit_parent_company_post',
        'Attribute to parent company (Bn. VND)': 'net_profit_parent_company',
        'Attribute to parent company YoY (%)': 'profit_growth',

        # === Vietnamese (lang='vi') ===
        # Revenue
        'Tăng trưởng doanh thu (%)': 'revenue_growth',
        'Doanh thu (đồng)': 'revenue',
        'Doanh thu bán hàng và cung cấp dịch vụ': 'revenue',
        # NOTE: Do not map revenue deductions into revenue; it can be negative and semantically different.
        'Doanh thu thuần': 'net_revenue',
        # Cost & Gross Profit
        'Giá vốn hàng bán': 'cost_of_goods_sold',
        'Lãi gộp': 'gross_profit',
        # Financial Income/Expense
        'Thu nhập tài chính': 'financial_income',
        'Chi phí tài chính': 'financial_expense',
        'Chi phí tiền lãi vay': 'financial_expense',
        'Lãi/lỗ từ công ty liên doanh': 'financial_income',
        'Lãi lỗ trong công ty liên doanh, liên kết': 'financial_income',
        # Operating Expenses
        'Chi phí bán hàng': 'operating_expenses',
        'Chi phí quản lý DN': 'operating_expenses',
        'Lãi/Lỗ từ hoạt động kinh doanh': 'operating_profit',
        # Other Income
        'Thu nhập khác': 'other_income',
        'Thu nhập/Chi phí khác': 'other_income',
        'Lợi nhuận khác': 'other_income',
        # Profit before/after tax
        'LN trước thuế': 'profit_before_tax',
        'Chi phí thuế TNDN hiện hành': 'corporate_income_tax',
        'Chi phí thuế TNDN hoãn lại': 'deferred_income_tax',
        'Lợi nhuận thuần': 'net_profit',
        # Minority & Parent
        'Cổ đông thiểu số': 'minority_interest',
        'Cổ đông của Công ty mẹ': 'net_profit_parent_company_post',
        'Lợi nhuận sau thuế của Cổ đông công ty mẹ (đồng)': 'net_profit_parent_company',
        'Tăng trưởng lợi nhuận (%)': 'profit_growth',
    }

    CASH_FLOW_MAPPING = {
        # === English (show_table=True) ===
        # Operating - Before working capital
        'Net Profit/Loss before tax': 'profit_before_tax',
        'Depreciation and Amortisation': 'depreciation_fixed_assets',
        'Provision for credit losses': 'provision_credit_loss_real_estate',
        'Unrealized foreign exchange gain/loss': 'profit_loss_from_disposal_fixed_assets',
        'Profit/Loss from investing activities': 'profit_loss_investment_activities',
        'Interest Expense': 'interest_income',
        'Operating profit before changes in working capital': 'net_cash_flow_from_operating_activities_before_working_capital',
        # Working capital changes
        'Increase/Decrease in receivables': 'increase_decrease_receivables',
        'Increase/Decrease in inventories': 'increase_decrease_inventory',
        'Increase/Decrease in payables': 'increase_decrease_payables',
        'Increase/Decrease in prepaid expenses': 'increase_decrease_prepaid_expenses',
        # Operating - Cash paid/received
        'Interest paid': 'interest_expense_paid',
        'Business Income Tax paid': 'corporate_income_tax_paid',
        'Other receipts from operating activities': 'other_cash_from_operating_activities',
        'Other payments on operating activities': 'other_cash_paid_for_operating_activities',
        # Operating - Net
        'Net cash inflows/outflows from operating activities': 'net_cash_from_operating_activities',
        # Investing
        'Purchase of fixed assets': 'purchase_purchase_fixed_assets',
        'Proceeds from disposal of fixed assets': 'proceeds_from_disposal_fixed_assets',
        'Loans granted, purchases of debt instruments (Bn. VND)': 'loans_other_collections',
        'Collection of loans, proceeds from sales of debts instruments (Bn. VND)': 'loans_other_collections',
        'Investment in other entities': 'investments_other_companies',
        'Proceeds from divestment in other entities': 'proceeds_from_sale_investments_other_companies',
        'Gain on Dividend': 'dividends_and_profits_received',
        'Net Cash Flows from Investing Activities': 'net_cash_from_investing_activities',
        # Financing
        'Increase in charter captial': 'increase_share_capital_contribution_equity',
        'Payments for share repurchases': 'payment_for_capital_contribution_buyback_shares',
        'Proceeds from borrowings': 'proceeds_from_borrowings',
        'Repayment of borrowings': 'repayments_of_borrowings',
        'Dividends paid': 'dividends_paid',
        'Cash flows from financial activities': 'net_cash_from_financing_activities',
        # Net & Cash position
        'Net increase/decrease in cash and cash equivalents': 'net_cash_flow_period',
        'Cash and cash equivalents': 'cash_and_cash_equivalents_beginning',
        'Cash and Cash Equivalents at the end of period': 'cash_and_cash_equivalents_ending',
        'Foreign exchange differences Adjustment': 'other_cash_from_financing_activities',

        # === Vietnamese (lang='vi') ===
        # Operating - Before working capital
        'Lãi/Lỗ ròng trước thuế': 'profit_before_tax',
        'Khấu hao TSCĐ': 'depreciation_fixed_assets',
        'Dự phòng RR tín dụng': 'provision_credit_loss_real_estate',
        'Lãi/Lỗ chênh lệch tỷ giá chưa thực hiện': 'profit_loss_from_disposal_fixed_assets',
        'Lãi/Lỗ từ hoạt động đầu tư': 'profit_loss_investment_activities',
        'Thu nhập lãi': 'interest_income',
        'Lưu chuyển tiền thuần từ HĐKD trước thay đổi VLĐ': 'net_cash_flow_from_operating_activities_before_working_capital',
        # Working capital changes
        'Tăng/Giảm các khoản phải thu': 'increase_decrease_receivables',
        'Tăng/Giảm hàng tồn kho': 'increase_decrease_inventory',
        'Tăng/Giảm các khoản phải trả': 'increase_decrease_payables',
        'Tăng/Giảm chi phí trả trước': 'increase_decrease_prepaid_expenses',
        # Operating - Cash paid/received
        'Chi phí lãi vay đã trả': 'interest_expense_paid',
        'Tiền thu nhập doanh nghiệp đã trả': 'corporate_income_tax_paid',
        'Tiền thu khác từ các hoạt động kinh doanh': 'other_cash_from_operating_activities',
        'Tiền chi khác từ các hoạt động kinh doanh': 'other_cash_paid_for_operating_activities',
        # Operating - Net
        'Lưu chuyển tiền tệ ròng từ các hoạt động SXKD': 'net_cash_from_operating_activities',
        # Investing
        'Mua sắm TSCĐ': 'purchase_purchase_fixed_assets',
        'Tiền thu được từ thanh lý tài sản cố định': 'proceeds_from_disposal_fixed_assets',
        'Tiền chi cho vay, mua công cụ nợ của đơn vị khác (đồng)': 'loans_other_collections',
        'Tiền thu hồi cho vay, bán lại các công cụ nợ của đơn vị khác (đồng)': 'loans_other_collections',
        'Đầu tư vào các doanh nghiệp khác': 'investments_other_companies',
        'Tiền thu từ việc bán các khoản đầu tư vào doanh nghiệp khác': 'proceeds_from_sale_investments_other_companies',
        'Tiền thu cổ tức và lợi nhuận được chia': 'dividends_and_profits_received',
        'Lưu chuyển từ hoạt động đầu tư': 'net_cash_from_investing_activities',
        # Financing
        'Tăng vốn cổ phần từ góp vốn và/hoặc phát hành cổ phiếu': 'increase_share_capital_contribution_equity',
        'Chi trả cho việc mua lại, trả cổ phiếu': 'payment_for_capital_contribution_buyback_shares',
        'Tiền thu được các khoản đi vay': 'proceeds_from_borrowings',
        'Tiền trả các khoản đi vay': 'repayments_of_borrowings',
        'Cổ tức đã trả': 'dividends_paid',
        'Lưu chuyển tiền từ hoạt động tài chính': 'net_cash_from_financing_activities',
        # Net & Cash position
        'Lưu chuyển tiền thuần trong kỳ': 'net_cash_flow_period',
        'Tiền và tương đương tiền': 'cash_and_cash_equivalents_beginning',
        'Tiền và tương đương tiền cuối kỳ': 'cash_and_cash_equivalents_ending',
        'Ảnh hưởng của chênh lệch tỷ giá': 'other_cash_from_financing_activities',
    }

    FINANCIAL_RATIOS_MAPPING = {
        # Valuation - English (show_table=True)
        'P/B': 'price_to_book',
        'P/E': 'price_to_earnings',
        'P/S': 'price_to_sales',
        'P/Cash Flow': 'price_to_cash_flow',
        'EV/EBITDA': 'ev_to_ebitda',
        'EV/EBIT': 'ev_to_ebit',
        # Market data - English
        'Market Capital (Bn. VND)': 'market_cap_billions',
        'Outstanding Share (Mil. Shares)': 'shares_outstanding_millions',
        'EPS (VND)': 'eps_vnd',
        'BVPS (VND)': 'bvps_vnd',
        # Leverage - English
        'Debt/Equity': 'debt_to_equity',
        '(ST+LT borrowings)/Equity': 'debt_to_equity_adjusted',
        'Fixed Asset-To-Equity': 'fixed_assets_to_equity',
        "Owners' Equity/Charter Capital": 'equity_to_charter_capital',
        'Financial Leverage': 'financial_leverage',
        # Efficiency - English
        'Asset Turnover': 'asset_turnover',
        'Fixed Asset Turnover': 'fixed_asset_turnover',
        'Days Sales Outstanding': 'days_sales_outstanding',
        'Days Inventory Outstanding': 'days_inventory_outstanding',
        'Days Payable Outstanding': 'days_payable_outstanding',
        'Cash Cycle': 'cash_conversion_cycle',
        'Inventory Turnover': 'inventory_turnover',
        # Profitability - English
        'Gross Profit Margin (%)': 'gross_margin',
        'EBIT Margin (%)': 'ebit_margin',
        'Net Profit Margin (%)': 'net_profit_margin',
        'ROE (%)': 'roe',
        'ROA (%)': 'roa',
        'ROIC (%)': 'roic',
        'EBITDA (Bn. VND)': 'ebitda_billions',
        'EBIT (Bn. VND)': 'ebit_billions',
        'Dividend yield (%)': 'dividend_payout_ratio',
        # Liquidity - English
        'Current Ratio': 'current_ratio',
        'Quick Ratio': 'quick_ratio',
        'Cash Ratio': 'cash_ratio',
        'Interest Coverage': 'interest_coverage_ratio',

        # === Vietnamese names (lang='vi') ===
        # Market data
        'Vốn hóa (Tỷ đồng)': 'market_cap_billions',
        'Số CP lưu hành (Triệu CP)': 'shares_outstanding_millions',
        # Leverage
        'Nợ/VCSH': 'debt_to_equity',
        '(Vay NH+DH)/VCSH': 'debt_to_equity_adjusted',
        'TSCĐ / Vốn CSH': 'fixed_assets_to_equity',
        'Vốn CSH/Vốn điều lệ': 'equity_to_charter_capital',
        'Đòn bẩy tài chính': 'financial_leverage',
        # Efficiency
        'Vòng quay tài sản': 'asset_turnover',
        'Vòng quay TSCĐ': 'fixed_asset_turnover',
        'Số ngày thu tiền bình quân': 'days_sales_outstanding',
        'Số ngày tồn kho bình quân': 'days_inventory_outstanding',
        'Số ngày thanh toán bình quân': 'days_payable_outstanding',
        'Chu kỳ tiền': 'cash_conversion_cycle',
        'Vòng quay hàng tồn kho': 'inventory_turnover',
        # Profitability
        'Biên EBIT (%)': 'ebit_margin',
        'Biên lợi nhuận gộp (%)': 'gross_margin',
        'Biên lợi nhuận ròng (%)': 'net_profit_margin',
        'ROIC (%)': 'roic',
        'EBITDA (Tỷ đồng)': 'ebitda_billions',
        'EBIT (Tỷ đồng)': 'ebit_billions',
        'Tỷ suất cổ tức (%)': 'dividend_payout_ratio',
        # Liquidity
        'Chỉ số thanh toán hiện thời': 'current_ratio',
        'Chỉ số thanh toán nhanh': 'quick_ratio',
        'Chỉ số thanh toán tiền mặt': 'cash_ratio',
        'Khả năng chi trả lãi vay': 'interest_coverage_ratio',
    }

    def __init__(self, db_connection, requests_per_minute: int = 30):
        """
        Khởi tạo updater

        Args:
            db_connection: Kết nối database SQLite
            requests_per_minute: Số requests tối đa mỗi phút (mặc định 30 - CONSERVATIVE cho VCI)
        """
        self.conn = db_connection

        # Rate limiting settings cho VCI (CONSERVATIVE):
        # - Limit thực tế: ~30-40 requests/phút (từ thực nghiệm)
        # - Dùng 30 để AN TOÀN tuyệt đối
        # - Delay: ~2.0s mỗi request
        self.max_requests_per_minute = requests_per_minute
        self.rate_limit_delay = max(2.0, 60.0 / requests_per_minute)  # Tối thiểu 2.0s

        # Track both per-minute and per-hour limits
        self.minute_request_count = 0
        self.hour_request_count = 0
        self.last_minute_reset = datetime.now()
        self.last_hour_reset = datetime.now()

        if not Finance:
            raise ImportError("Không thể import vnstock. Vui lòng kiểm tra lại cài đặt.")

    def _check_rate_limit(self):
        """
        Kiểm tra và xử lý rate limit cho vnstock 3.x
        Giới hạn: ~60 requests/phút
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

        # Kiểm tra giới hạn giờ cho vnstock (~1800 requests/giờ với 30 req/phút)
        if self.hour_request_count >= 1700:  # Buffer 100 requests
            wait_time = 3600 - time_since_hour_reset
            logger.warning(f"Đạt giới hạn giờ, đợi {wait_time:.0f} giây...")
            time.sleep(wait_time)
            self.hour_request_count = 0
            self.last_hour_reset = datetime.now()

        # Kiểm tra giới hạn phút (30 requests/phút)
        elif self.minute_request_count >= self.max_requests_per_minute - 2:  # Buffer 2 requests
            wait_time = 60 - time_since_minute_reset
            logger.warning(f"Đạt giới hạn phút, đợi {wait_time:.1f} giây...")
            time.sleep(wait_time)
            self.minute_request_count = 0
            self.last_minute_reset = datetime.now()

        # Đợi để tránh rate limit (~2s cho VCI conservative)
        time.sleep(self.rate_limit_delay)

        # Tăng counters
        self.minute_request_count += 1
        self.hour_request_count += 1

        # Log progress
        if self.minute_request_count % 15 == 0:
            logger.info(f"Đã gửi {self.minute_request_count} requests/phút, {self.hour_request_count} requests/giờ")

    def _parse_period(self, period_str: str) -> tuple:
        """
        Parse period string để lấy year và quarter

        Args:
            period_str: Chuỗi period dạng '2024-Q4' hoặc '2024'

        Returns:
            tuple: (year, quarter) hoặc (year, None)
        """
        if 'Q' in period_str.upper():
            # 2024-Q4 -> (2024, 4)
            match = re.search(r'(\d{4})-Q(\d)', period_str.upper())
            if match:
                year = int(match.group(1))
                quarter = int(match.group(2))
                return year, quarter
        # Try parsing as year only
        try:
            year = int(period_str)
            return year, None
        except (ValueError, TypeError):
            pass
        return None, None

    def _needs_update(self, symbol: str, report_type: str, period: str, current_year: int) -> bool:
        """
        Kiểm tra xem symbol có cần cập nhật không (smart update)

        Args:
            symbol: Mã cổ phiếu
            report_type: Loại báo cáo ('balance_sheet', 'income_statement', 'cash_flow', 'financial_ratios')
            period: 'year' hoặc 'quarter'
            current_year: Năm hiện tại

        Returns:
            bool: True nếu cần cập nhật, False nếu data còn mới
        """
        try:
            table_name = {
                'balance_sheet': 'balance_sheet',
                'income_statement': 'income_statement',
                'cash_flow': 'cash_flow_statement',
                'financial_ratios': 'financial_ratios'
            }.get(report_type)

            if not table_name:
                return True

            # **KEY FIX: Filter theo period**
            # - For most tables: year => quarter IS NULL, quarter => quarter IS NOT NULL
            # - For financial_ratios: vnstock uses Kỳ=5 for yearly (FY), so treat quarter=5 as yearly
            if period == 'year':
                period_filter = "AND quarter IS NULL"
                if table_name == 'financial_ratios':
                    period_filter = "AND (quarter IS NULL OR quarter = 5)"
            else:  # period='quarter'
                period_filter = "AND quarter IS NOT NULL"
                if table_name == 'financial_ratios':
                    period_filter = "AND quarter IS NOT NULL AND quarter != 5"

            # Kiểm tra xem đã có data chưa (filter theo period)
            query = f"""
                SELECT MAX(year) as latest_year,
                       MAX(updated_at) as last_update,
                       COUNT(*) as record_count
                FROM {table_name}
                WHERE symbol = ?
                {period_filter}
            """
            result = self.conn.execute(query, (symbol,)).fetchone()

            if not result or not result['latest_year']:
                # Chưa có data nào
                return True

            latest_year = result['latest_year']
            last_update = result['last_update']
            record_count = result['record_count']

            # Nếu có bản ghi nhưng toàn bộ cột quan trọng đều NULL => data lỗi/mapping lỗi => cần update lại
            try:
                validity_conditions = {
                    'balance_sheet': "(total_assets IS NOT NULL OR equity_total IS NOT NULL OR liabilities_total IS NOT NULL)",
                    'income_statement': "(revenue IS NOT NULL OR net_revenue IS NOT NULL OR net_profit IS NOT NULL OR profit_before_tax IS NOT NULL)",
                    'cash_flow_statement': "(net_cash_flow_period IS NOT NULL OR net_cash_from_operating_activities IS NOT NULL)",
                    'financial_ratios': "(price_to_book IS NOT NULL OR market_cap_billions IS NOT NULL OR price_to_earnings IS NOT NULL)",
                }
                valid_where = validity_conditions.get(table_name)
                if valid_where:
                    valid_query = f"SELECT COUNT(*) FROM {table_name} WHERE symbol = ? {period_filter} AND {valid_where}"
                    valid_count = self.conn.execute(valid_query, (symbol,)).fetchone()[0]
                    if record_count and valid_count == 0:
                        logger.info(f"{symbol}: Có dữ liệu nhưng không có chỉ tiêu mapped ({table_name}), sẽ update lại")
                        return True
            except Exception:
                pass

            # Logic update:
            # - Nếu không có bản ghi nào: Cần update
            # - Nếu latest_year < current_year: Cần update (thiếu data năm nay)
            # - Nếu last_update > 30 ngày: Cần refresh (data có thể cũ)
            from datetime import datetime, timedelta

            if last_update:
                try:
                    last_update_dt = datetime.strptime(last_update, '%Y-%m-%d %H:%M:%S')
                    days_since_update = (datetime.now() - last_update_dt).days

                    # **KEY LOGIC: Nếu data còn mới (< 30 ngày) → SKIP**
                    # Dù có thiếu data năm nay cũng skip (vì API cũng chưa có data năm nay)
                    if days_since_update <= 30:
                        logger.debug(f"{symbol}: Data còn mới ({days_since_update} ngày), skip (dù thiếu năm {current_year})")
                        return False
                    else:
                        # Data cũ (> 30 ngày) → Cần update
                        logger.debug(f"{symbol}: Data cũ {days_since_update} ngày, cần update")
                        return True
                except:
                    pass  # Lỗi parse datetime, tiếp tục check logic cũ
            else:
                # Không có last_update → Data cũ → Cần update
                return True

            # Check năm hiện tại - CHỈ UPDATE nếu đã qua Q1 VÀ data cũ
            if latest_year < current_year:
                # Check xem đã qua Q1 chưa (tháng 4 trở đi)
                current_month = datetime.now().month
                current_day = datetime.now().day

                # Nếu đã qua 1/4 (tháng 4) thì check thiếu data năm nay
                if current_month > 4 or (current_month == 4 and current_day >= 1):
                    logger.debug(f"{symbol}: Thiếu data năm {current_year} (chỉ có đến {latest_year}), đã qua Q1")
                    return True
                else:
                    # Còn Q1, data đến năm trước vẫn được coi là mới
                    logger.debug(f"{symbol}: Data đến {latest_year} vẫn còn mới (chưa qua Q1/{current_year})")

            # Data còn mới, không cần update
            logger.debug(f"{symbol} - {report_type}: Bỏ qua (data còn mới, latest: {latest_year}, {record_count} records)")
            return False

        except Exception as e:
            logger.error(f"Lỗi kiểm tra needs_update cho {symbol}: {e}")
            return True  # Mặc định update nếu có lỗi

    def _map_and_clean_data(self, df: pd.DataFrame, mapping: Dict[str, str]) -> List[Dict]:
        """
        Map DataFrame columns sang database fields và clean data

        Args:
            df: DataFrame từ API
            mapping: Dict mapping tên cột API -> tên cột database

        Returns:
            List[Dict]: Danh sách các row đã được map
        """
        result = []

        for _, row in df.iterrows():
            record = {}

            is_multi = isinstance(df.columns, pd.MultiIndex)

            # Map các cột theo mapping
            for api_col, db_col in mapping.items():
                value = None

                # Direct match (works for normal columns, and for tuple keys in MultiIndex)
                if api_col in row.index:
                    value = row[api_col]
                # Fallback for MultiIndex: allow mapping by level-1 label (e.g. 'P/E')
                elif is_multi and isinstance(api_col, str):
                    # Find ('<group>', api_col)
                    matches = [
                        idx for idx in row.index
                        if isinstance(idx, tuple) and len(idx) >= 2 and idx[-1] == api_col
                    ]
                    if len(matches) == 1:
                        value = row[matches[0]]

                if value is not None:
                    # Chuyển đổi giá trị
                    if pd.isna(value) or value == '' or value == 'None':
                        mapped_value = None
                    elif isinstance(value, (int, float)):
                        mapped_value = float(value) if not pd.isna(value) else None
                    else:
                        # Try to convert to float
                        try:
                            mapped_value = float(value)
                        except (ValueError, TypeError):
                            mapped_value = None

                    # Collision rule (academic safety):
                    # - Keep the FIRST non-null mapped value for a db_col (mapping dict is ordered).
                    # - Allow later mappings to fill ONLY when the current value is None.
                    if db_col not in record or record.get(db_col) is None:
                        record[db_col] = mapped_value
                    else:
                        # Keep existing value; optionally log when a second non-null differs.
                        if mapped_value is not None and mapped_value != record.get(db_col):
                            logger.debug(
                                f"Mapping collision for '{db_col}': keeping existing={record.get(db_col)}; "
                                f"ignoring new={mapped_value} from api_col='{api_col}'"
                            )

            # Parse period - handle both regular and MultiIndex columns
            period_str = None
            year_val = None
            quarter_val = None

            # Try MultiIndex columns first (for financial_ratios)
            if is_multi:
                # Look for ('Meta', 'yearReport') or ('Meta', 'Năm') and ('Meta', 'lengthReport') or ('Meta', 'Kỳ')
                # Updated 2026-02-14: API changed from Vietnamese to English
                year_col = None
                quarter_col = None

                # Find year column (support both old Vietnamese and new English names)
                for idx in row.index:
                    if isinstance(idx, tuple) and len(idx) >= 2:
                        if idx[1] in ('yearReport', 'Năm'):
                            year_col = idx
                        elif idx[1] in ('lengthReport', 'Kỳ'):
                            quarter_col = idx

                if year_col:
                    year_val = row[year_col]
                    if pd.notna(year_val):
                        year_val = int(year_val)
                if quarter_col:
                    quarter_val = row[quarter_col]
                    if pd.notna(quarter_val):
                        quarter_val = int(quarter_val)

                # Create period string
                # NOTE: vnstock uses lengthReport=5/Kỳ=5 for yearly (FY). Normalize FY => quarter=None.
                if quarter_val == 5:
                    quarter_val = None

                if year_val and quarter_val:
                    period_str = f"{year_val}-Q{quarter_val}"
                elif year_val:
                    period_str = str(year_val)
            else:
                # Regular columns
                # BUG FIX: Need to check both 'Năm' (year) AND 'Kỳ' (quarter) columns
                # API returns quarterly data with separate 'Năm' and 'Kỳ' columns, not a combined 'period' column

                # Get year from 'Năm' column
                if 'Năm' in row.index:
                    year_val = row['Năm']
                    if pd.notna(year_val):
                        year_val = int(year_val)

                # Get quarter from 'Kỳ' column (THIS WAS MISSING!)
                if 'Kỳ' in row.index:
                    quarter_val = row['Kỳ']
                    if pd.notna(quarter_val):
                        quarter_val = int(quarter_val)

                # Build period string
                if year_val and quarter_val:
                    period_str = f"{year_val}-Q{quarter_val}"
                elif year_val:
                    period_str = str(year_val)
                elif 'period' in row.index:
                    period_str = str(row['period'])
                    year_val, quarter_val = self._parse_period(period_str)

            record['year'] = year_val
            record['quarter'] = quarter_val
            record['period'] = period_str if period_str else f"{year_val if year_val else 'UNKNOWN'}"

            result.append(record)

        return result

    def update_balance_sheet(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year'
    ) -> int:
        """
        Cập nhật bảng cân đối kế toán

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật bảng cân đối kế toán cho {symbol} (period: {period})...")

            self._check_rate_limit()

            # Lấy dữ liệu từ API - vnstock 3.x
            fin = Finance(symbol=symbol, period=period, source='VCI')
            df = fin.balance_sheet(lang='vi', mode='raw')

            if df.empty:
                logger.warning(f"Không có dữ liệu bảng cân đối kế toán cho {symbol}")
                return 0

            # Map và clean data
            records = self._map_and_clean_data(df, self.BALANCE_SHEET_MAPPING)

            if not records:
                logger.warning(f"Không có bản ghi nào sau khi map dữ liệu cho {symbol}")
                return 0

            # Xóa dữ liệu cũ
            if period == 'year':
                self.conn.execute(
                    "DELETE FROM balance_sheet WHERE symbol = ? AND quarter IS NULL",
                    (symbol,)
                )
            else:
                self.conn.execute(
                    "DELETE FROM balance_sheet WHERE symbol = ? AND quarter IS NOT NULL",
                    (symbol,)
                )

            # Chèn dữ liệu mới
            count = 0
            for record in records:
                # Lưu thêm full data JSON
                record['data_json'] = json.dumps(record, ensure_ascii=False)
                record['symbol'] = symbol
                record['source'] = 'VCI'  # VNSTOCK_DATA mặc định dùng VCI

                # Build INSERT query
                columns = list(record.keys())
                placeholders = ', '.join(['?' for _ in columns])
                columns_str = ', '.join(columns)

                self.conn.execute(f'''
                    INSERT OR REPLACE INTO balance_sheet ({columns_str})
                    VALUES ({placeholders})
                ''', tuple(record.values()))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi bảng cân đối kế toán cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật bảng cân đối kế toán cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_income_statement(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year'
    ) -> int:
        """
        Cập nhật báo cáo kết quả kinh doanh

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật báo cáo kết quả kinh doanh cho {symbol} (period: {period})...")

            self._check_rate_limit()

            # Lấy dữ liệu từ API - vnstock 3.x
            fin = Finance(symbol=symbol, period=period, source='VCI')
            df = fin.income_statement(lang='vi', mode='raw')

            if df.empty:
                logger.warning(f"Không có dữ liệu báo cáo kết quả kinh doanh cho {symbol}")
                return 0

            # Map và clean data
            records = self._map_and_clean_data(df, self.INCOME_STATEMENT_MAPPING)

            if not records:
                logger.warning(f"Không có bản ghi nào sau khi map dữ liệu cho {symbol}")
                return 0

            # Xóa dữ liệu cũ
            if period == 'year':
                self.conn.execute(
                    "DELETE FROM income_statement WHERE symbol = ? AND quarter IS NULL",
                    (symbol,)
                )
            else:
                self.conn.execute(
                    "DELETE FROM income_statement WHERE symbol = ? AND quarter IS NOT NULL",
                    (symbol,)
                )

            # Chèn dữ liệu mới
            count = 0
            for record in records:
                # Lưu thêm full data JSON
                record['data_json'] = json.dumps(record, ensure_ascii=False)
                record['symbol'] = symbol
                record['source'] = 'VCI'  # VNSTOCK_DATA mặc định dùng VCI

                # Build INSERT query
                columns = list(record.keys())
                placeholders = ', '.join(['?' for _ in columns])
                columns_str = ', '.join(columns)

                self.conn.execute(f'''
                    INSERT OR REPLACE INTO income_statement ({columns_str})
                    VALUES ({placeholders})
                ''', tuple(record.values()))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi báo cáo kết quả kinh doanh cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật báo cáo kết quả kinh doanh cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_cash_flow_statement(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year'
    ) -> int:
        """
        Cập nhật báo cáo lưu chuyển tiền tệ

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật báo cáo lưu chuyển tiền tệ cho {symbol} (period: {period})...")

            self._check_rate_limit()

            # Lấy dữ liệu từ API - vnstock 3.x
            fin = Finance(symbol=symbol, period=period, source='VCI')
            df = fin.cash_flow(lang='vi', mode='raw')

            if df.empty:
                logger.warning(f"Không có dữ liệu báo cáo lưu chuyển tiền tệ cho {symbol}")
                return 0

            # Map và clean data
            records = self._map_and_clean_data(df, self.CASH_FLOW_MAPPING)

            if not records:
                logger.warning(f"Không có bản ghi nào sau khi map dữ liệu cho {symbol}")
                return 0

            # Xóa dữ liệu cũ
            if period == 'year':
                self.conn.execute(
                    "DELETE FROM cash_flow_statement WHERE symbol = ? AND quarter IS NULL",
                    (symbol,)
                )
            else:
                self.conn.execute(
                    "DELETE FROM cash_flow_statement WHERE symbol = ? AND quarter IS NOT NULL",
                    (symbol,)
                )

            # Chèn dữ liệu mới
            count = 0
            for record in records:
                # Lưu thêm full data JSON
                record['data_json'] = json.dumps(record, ensure_ascii=False)
                record['symbol'] = symbol
                record['source'] = 'VCI'  # VNSTOCK_DATA mặc định dùng VCI

                # Build INSERT query
                columns = list(record.keys())
                placeholders = ', '.join(['?' for _ in columns])
                columns_str = ', '.join(columns)

                self.conn.execute(f'''
                    INSERT OR REPLACE INTO cash_flow_statement ({columns_str})
                    VALUES ({placeholders})
                ''', tuple(record.values()))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi báo cáo lưu chuyển tiền tệ cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật báo cáo lưu chuyển tiền tệ cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_financial_ratios(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year'
    ) -> int:
        """
        Cập nhật chỉ số tài chính

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')

        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info(f"Bắt đầu cập nhật chỉ số tài chính cho {symbol} (period: {period})...")

            self._check_rate_limit()

            # Lấy dữ liệu từ API - vnstock 3.x
            fin = Finance(symbol=symbol, period=period, source='VCI')
            df = fin.ratio(lang='vi', mode='raw')

            if df.empty:
                logger.warning(f"Không có dữ liệu chỉ số tài chính cho {symbol}")
                return 0

            # Map và clean data
            records = self._map_and_clean_data(df, self.FINANCIAL_RATIOS_MAPPING)

            if not records:
                logger.warning(f"Không có bản ghi nào sau khi map dữ liệu cho {symbol}")
                return 0

            # Xóa dữ liệu cũ
            if period == 'year':
                self.conn.execute(
                    "DELETE FROM financial_ratios WHERE symbol = ? AND (quarter IS NULL OR quarter = 5)",
                    (symbol,)
                )
            else:
                self.conn.execute(
                    "DELETE FROM financial_ratios WHERE symbol = ? AND quarter IS NOT NULL AND quarter != 5",
                    (symbol,)
                )

            # Chèn dữ liệu mới
            count = 0
            for record in records:
                # Lưu thêm full data JSON
                record['data_json'] = json.dumps(record, ensure_ascii=False)
                record['symbol'] = symbol
                record['source'] = 'VCI'  # VNSTOCK_DATA mặc định dùng VCI

                # Build INSERT query
                columns = list(record.keys())
                placeholders = ', '.join(['?' for _ in columns])
                columns_str = ', '.join(columns)

                self.conn.execute(f'''
                    INSERT OR REPLACE INTO financial_ratios ({columns_str})
                    VALUES ({placeholders})
                ''', tuple(record.values()))
                count += 1

            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi chỉ số tài chính cho {symbol}")
            return count

        except Exception as e:
            logger.error(f"Lỗi cập nhật chỉ số tài chính cho {symbol}: {e}")
            self.conn.rollback()
            return 0

    def update_all_financial_reports(
        self,
        symbol: str,
        period: Literal['year', 'quarter'] = 'year',
        force_update: bool = False
    ) -> Dict[str, int]:
        """
        Cập nhật tất cả báo cáo tài chính cho một mã cổ phiếu

        Args:
            symbol: Mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')
            force_update: Bắt buộc update tất cả (default: False - tự động skip data còn mới)

        Returns:
            Dict[str, int]: Số bản ghi đã cập nhật cho từng loại báo cáo
        """
        results = {}
        current_year = datetime.now().year
        report_types = ['balance_sheet', 'income_statement', 'cash_flow', 'financial_ratios']

        try:
            logger.info(f"Bắt đầu cập nhật tất cả báo cáo tài chính cho {symbol}...")

            for report_type in report_types:
                # === SMART UPDATE: CHECK NẾU CẦN UPDATE ===
                if not force_update:
                    needs_update = self._needs_update(symbol, report_type, period, current_year)
                    if not needs_update:
                        logger.info(f"  ⊙ Skip {report_type} cho {symbol} (data còn mới)")
                        results[report_type] = 0
                        continue

                # CẬP NHẬT REPORT
                logger.info(f"  → Đang cập nhật {report_type} cho {symbol}...")

                if report_type == 'balance_sheet':
                    count = self.update_balance_sheet(symbol, period)
                elif report_type == 'income_statement':
                    count = self.update_income_statement(symbol, period)
                elif report_type == 'cash_flow':
                    count = self.update_cash_flow_statement(symbol, period)
                elif report_type == 'financial_ratios':
                    count = self.update_financial_ratios(symbol, period)

                results[report_type] = count

            total_records = sum(results.values())
            logger.info(f"Hoàn thành cập nhật {total_records} bản ghi báo cáo tài chính cho {symbol}")

            return results

        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả báo cáo tài chính cho {symbol}: {e}")
            return results

    def update_multiple_companies(
        self,
        symbols: List[str],
        period: Literal['year', 'quarter'] = 'year'
    ) -> Dict[str, Dict[str, int]]:
        """
        Cập nhật báo cáo tài chính cho nhiều mã cổ phiếu

        Args:
            symbols: Danh sách mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')

        Returns:
            Dict[str, Dict[str, int]]: Kết quả cập nhật cho từng mã
        """
        all_results = {}

        for symbol in symbols:
            try:
                all_results[symbol] = self.update_all_financial_reports(symbol, period)
            except Exception as e:
                logger.error(f"Lỗi cập nhật báo cáo tài chính cho {symbol}: {e}")
                all_results[symbol] = {}

        return all_results

    def update_multiple_companies_smart(
        self,
        symbols: List[str],
        period: Literal['year', 'quarter'] = 'year',
        force_update: bool = False,
        batch_size: int = 5,
        pause_between_batches: int = 120
    ) -> Dict[str, Dict[str, int]]:
        """
        Cập nhật báo cáo tài chính cho nhiều mã cổ phiếu với smart batching
        - Tự động chia batch để tránh rate limit
        - Show progress theo batch
        - Skip data còn mới (nếu force_update=False)

        Args:
            symbols: Danh sách mã cổ phiếu
            period: Kỳ báo cáo ('year' hoặc 'quarter')
            force_update: Bắt buộc update tất cả (default: False)
            batch_size: Số symbols mỗi batch (mặc định 5 - CONSERVATIVE cho VCI)
            pause_between_batches: Pause giữa các batch (giây, mặc định 120s - khuyến nghị)

        Returns:
            Dict[str, Dict[str, int]]: Kết quả cập nhật cho từng mã
        """
        all_results = {}

        # Chia thành các batches
        batches = [symbols[i:i + batch_size] for i in range(0, len(symbols), batch_size)]

        print(f"\n{'='*60}")
        print(f"📊 SMART BATCH UPDATE - BÁO CÁO TÀI CHÍNH (VNSTOCK 3.x)")
        print(f"{'='*60}")
        print(f"Total symbols: {len(symbols)}")
        print(f"Batch size: {batch_size}")
        print(f"Number of batches: {len(batches)}")
        print(f"Period: {period} | Source: VCI (vnstock 3.x)")
        print(f"Force update: {force_update}")
        print(f"⚡ Rate: 30 req/phút (CONSERVATIVE - AN TOÀN)")
        print(f"⏱️  Delay: 2.0s/request")
        print(f"{'='*60}\n")

        for batch_idx, batch in enumerate(batches, 1):
            print(f"\n{'='*60}")
            print(f"BATCH {batch_idx}/{len(batches)}")
            print(f"{'='*60}")

            batch_results = {}
            completed_in_batch = 0
            skipped_in_batch = 0

            for symbol in batch:
                try:
                    result = self.update_all_financial_reports(
                        symbol, period, force_update=force_update
                    )

                    # Kiểm tra có skip không
                    total = sum(result.values())
                    if total == 0:
                        skipped_in_batch += 1
                        print(f"  ⊙ {symbol}: Skipped (data còn mới)")
                    else:
                        completed_in_batch += 1
                        print(f"  ✅ {symbol}: {total} records")

                    batch_results[symbol] = result

                except Exception as e:
                    print(f"  ❌ {symbol}: Error - {e}")
                    batch_results[symbol] = {}

            all_results.update(batch_results)

            # Statistics cho batch này
            print(f"\n📈 Batch {batch_idx} Statistics:")
            print(f"  - Completed: {completed_in_batch}")
            print(f"  - Skipped: {skipped_in_batch}")
            print(f"  - Total: {len(batch)}")

            # SMART PAUSE: Chỉ pause nếu CÓ requests API
            # Nếu toàn bộ batch đều SKIP → Không cần pause (không có API calls)
            if batch_idx < len(batches):
                if completed_in_batch == 0:
                    # Batch toàn skip → Không cần pause
                    print(f"\n⚡ Batch toàn SKIP (0 API calls) → Move to next batch immediately")
                else:
                    # Batch có API calls → Pause bình thường
                    print(f"\n⏸️  Pausing {pause_between_batches}s trước batch tiếp theo...")
                    print(f"   (Để tránh rate limit: {pause_between_batches}s pause + 2s delay per request)")
                    time.sleep(pause_between_batches)

        # Final summary
        print(f"\n{'='*60}")
        print(f"🎉 ALL BATCHES COMPLETED")
        print(f"{'='*60}")

        total_completed = sum(1 for r in all_results.values() if sum(r.values()) > 0)
        total_skipped = len(symbols) - total_completed

        print(f"Total completed: {total_completed}/{len(symbols)}")
        print(f"Total skipped: {total_skipped}/{len(symbols)}")

        return all_results


# ============================================================================
# CLI INTERFACE - Chạy trực tiếp file này mà không cần import
# ============================================================================
def main():
    """
    CLI interface để chạy file độc lập
    Ví dụ: python3 -m stock_database.financial_reports_updater
    hoặc: cd stock_database && python3 financial_reports_updater.py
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

    print("🚀 Bắt đầu tải báo cáo tài chính...")

    with StockDatabase(str(default_db_path())) as db:
        updater = db.financial_updater

        print("📊 Đang tải báo cáo tài chính từ vnstock_data API...")

        # Lựa chọn chế độ update
        print("\n=== LỰA CHỌN CHẾ ĐỘ UPDATE ===")
        print("1. 🚀 SMART UPDATE (Khuyến nghị)")
        print("   → Tự động skip data còn mới (< 30 ngày)")
        print("   → Giảm 90% requests, tiết kiệm thời gian")
        print("2. 🔁 FORCE UPDATE")
        print("   → Cập nhật TẤT CẢ kể cả data đã có")
        print("   → Tốn nhiều requests, dùng khi cần refresh data")
        print("3. ⚙️  CUSTOM SELECT")
        print("   → Chỉ update 1-2 loại báo cáo cụ thể")
        print("   → Tiết kiệm requests hơn mode 1")

        mode_choice = input("\nNhập lựa chọn (1-3): ").strip()

        # Lựa chọn kỳ báo cáo
        print("\n=== LỰA CHỌN KỲ BÁO CÁO ===")
        print("1. Báo cáo năm (year)")
        print("2. Báo cáo quý (quarter)")

        period_choice = input("\nNhập lựa chọn (1-2): ").strip()
        period = 'year' if period_choice == '1' else 'quarter'

        # NOTE: VNSTOCK_DATA (phiên bản mới 21/7/2025) chỉ dùng nguồn VCI
        print("\n📌 NGUỒN DỮ LIỆU: VCI (vnstock_data - mặc định)")

        print("\n=== LỰA CHỌN PHẠM VI ===")
        print("1. Tất cả cổ phiếu đang niêm yết")
        print("2. Một cổ phiếu cụ thể")
        print("3. Danh sách cổ phiếu (cách nhau bằng dấu phẩy)")
        print("4. Cổ phiếu theo sàn (HOSE/HNX/UPCOM)")
        print("5. Cổ phiếu theo chỉ số (VN30/VN100/HNX30)")

        scope_choice = input("\nNhập lựa chọn (1-5): ").strip()

        # Xử lý custom select (mode 3)
        selected_reports = None
        if mode_choice == '3':
            print("\n=== CHỌN LOẠI BÁO CÁO CẦN UPDATE ===")
            print("Nhập số thứ tự cách nhau bằng dấu phẩy (ví dụ: 1,2)")
            print("1. Bảng cân đối kế toán")
            print("2. Báo cáo kết quả kinh doanh")
            print("3. Báo cáo lưu chuyển tiền tệ")
            print("4. Chỉ số tài chính")

            reports_input = input("\nNhập lựa chọn: ").strip()
            report_map = {
                '1': 'balance_sheet',
                '2': 'income_statement',
                '3': 'cash_flow',
                '4': 'financial_ratios'
            }
            selected_reports = [report_map[r.strip()] for r in reports_input.split(',') if r.strip() in report_map]

            if not selected_reports:
                print("❌ Lựa chọn không hợp lệ!")
                return

            print(f"\nĐã chọn: {', '.join(selected_reports)}")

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

        print(f"\n🔄 Bắt đầu cập nhật báo cáo tài chính cho {len(symbols)} cổ phiếu...")
        print(f"📅 Kỳ báo cáo: {period}")
        print(f"📊 Nguồn dữ liệu: VCI (vnstock 3.x - Stable)")
        print(f"⚡ Rate limit: 30 req/phút (CONSERVATIVE - AN TOÀN)")

        # Xử lý theo mode
        if mode_choice == '1':
            # === SMART UPDATE ===
            print("\n🚀 CHẾ ĐỘ: SMART UPDATE")
            print("   → Tự động skip data còn mới (< 30 ngày)")
            print("   → Sử dụng batching để tránh rate limit\n")

            results = updater.update_multiple_companies_smart(
                symbols=symbols,
                period=period,
                force_update=False,  # Skip data cũ
                batch_size=5,
                pause_between_batches=120
            )

        elif mode_choice == '2':
            # === FORCE UPDATE ===
            print("\n🔁 CHẾ ĐỘ: FORCE UPDATE")
            print("   → Cập nhật TẤT CẢ data")
            print("   → Sử dụng batching để tránh rate limit\n")

            results = updater.update_multiple_companies_smart(
                symbols=symbols,
                period=period,
                force_update=True,  # Update tất cả
                batch_size=5,
                pause_between_batches=120
            )

        elif mode_choice == '3':
            # === CUSTOM SELECT ===
            print(f"\n⚙️  CHẾ ĐỘ: CUSTOM SELECT")
            print(f"   → Chỉ update: {', '.join(selected_reports)}")
            print(f"   → Sử dụng batching để tránh rate limit\n")

            results = {}
            batch_size_custom = 5
            batches = [symbols[i:i + batch_size_custom] for i in range(0, len(symbols), batch_size_custom)]

            for batch_idx, batch in enumerate(batches, 1):
                print(f"\n{'='*60}")
                print(f"BATCH {batch_idx}/{len(batches)}")
                print(f"{'='*60}")

                for symbol in batch:
                    try:
                        result = {}
                        for report_type in selected_reports:
                            if report_type == 'balance_sheet':
                                count = updater.update_balance_sheet(symbol, period)
                                result['balance_sheet'] = count
                            elif report_type == 'income_statement':
                                count = updater.update_income_statement(symbol, period)
                                result['income_statement'] = count
                            elif report_type == 'cash_flow':
                                count = updater.update_cash_flow_statement(symbol, period)
                                result['cash_flow'] = count
                            elif report_type == 'financial_ratios':
                                count = updater.update_financial_ratios(symbol, period)
                                result['financial_ratios'] = count

                        total = sum(result.values())
                        if total > 0:
                            print(f"  ✅ {symbol}: {total} records ({', '.join(selected_reports)})")
                        else:
                            print(f"  ⊙ {symbol}: Skipped")
                        results[symbol] = result

                    except Exception as e:
                        print(f"  ❌ {symbol}: Error - {e}")
                        results[symbol] = {}

                # SMART PAUSE: Chỉ pause nếu CÓ requests API
                batch_completed = sum(1 for r in results.values() if sum(r.values()) > 0)

                if batch_idx < len(batches):
                    if batch_completed == 0:
                        # Batch toàn skip → Không cần pause
                        print(f"\n⚡ Batch toàn SKIP (0 API calls) → Move to next batch immediately")
                    else:
                        # Batch có API calls → Pause bình thường
                        print(f"\n⏸️  Pausing 120s trước batch tiếp theo...")
                        print(f"   (Để tránh rate limit: 120s pause + 2s delay per request)")
                        time.sleep(120)

        else:
            print("❌ Lựa chọn chế độ không hợp lệ!")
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
                for report_type, count in result.items():
                    if report_type not in total_by_type:
                        total_by_type[report_type] = 0
                    total_by_type[report_type] += count

        print(f"  - Số cổ phiếu cập nhật thành công: {successful_symbols}/{len(symbols)}")

        for report_type, total in total_by_type.items():
            type_name = {
                'balance_sheet': 'Bảng cân đối kế toán',
                'income_statement': 'Báo cáo kết quả kinh doanh',
                'cash_flow': 'Báo cáo lưu chuyển tiền tệ',
                'financial_ratios': 'Chỉ số tài chính'
            }.get(report_type, report_type)
            print(f"  - {type_name}: {total:,} bản ghi")

        print("\n🎉 Database báo cáo tài chính đã sẵn sàng sử dụng!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy thao tác bởi người dùng")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        print("\n💡 Gợi ý:")
        print("1. Đảm bảo đã cài đặt thư viện: pip install vnstock_data")
        print("2. Kiểm tra kết nối internet")
        print("3. Thử lại sau vài phút nếu API bị lỗi")
