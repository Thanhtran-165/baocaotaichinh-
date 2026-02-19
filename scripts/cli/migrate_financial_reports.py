#!/usr/bin/env python3
"""
Script migrate database để tạo các bảng báo cáo tài chính mới
Usage: python3 scripts/cli/migrate_financial_reports.py
"""

import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
from stock_database.schema import CREATE_TABLES_SQL, CREATE_INDEXES_SQL
from stock_database.paths import default_db_path


def migrate_financial_reports_tables():
    """
    Tạo các bảng báo cáo tài chính mới nếu chưa tồn tại
    """
    print("🚀 Bắt đầu migrate database...")
    print("=" * 50)

    with StockDatabase(str(default_db_path())) as db:
        conn = db.conn

        # Danh sách các bảng báo cáo tài chính cần tạo
        financial_tables = [
            'financial_reports',
            'balance_sheet',
            'income_statement',
            'cash_flow_statement',
            'financial_ratios'
        ]

        print("\n📊 Tạo các bảng báo cáo tài chính:")

        for table_name in financial_tables:
            try:
                if table_name in CREATE_TABLES_SQL:
                    conn.execute(CREATE_TABLES_SQL[table_name])
                    print(f"  ✅ Đã tạo bảng: {table_name}")
                else:
                    print(f"  ⚠️  Không tìm thấy định nghĩa bảng: {table_name}")
            except Exception as e:
                print(f"  ❌ Lỗi tạo bảng {table_name}: {e}")

        print("\n📊 Tạo các index:")

        # Tạo các index cho báo cáo tài chính
        financial_indexes = [
            'idx_financial_reports_symbol',
            'idx_financial_reports_type',
            'idx_financial_reports_year',
            'idx_financial_reports_period',
            'idx_balance_sheet_symbol',
            'idx_balance_sheet_year',
            'idx_balance_sheet_period',
            'idx_income_statement_symbol',
            'idx_income_statement_year',
            'idx_income_statement_period',
            'idx_cash_flow_symbol',
            'idx_cash_flow_year',
            'idx_cash_flow_period',
            'idx_ratios_symbol',
            'idx_ratios_year',
            'idx_ratios_period'
        ]

        # Lấy danh sách các index SQL từ schema
        index_sql_dict = {}
        for index_sql in CREATE_INDEXES_SQL:
            for index_name in financial_indexes:
                if index_name in index_sql:
                    index_sql_dict[index_name] = index_sql

        for index_name in financial_indexes:
            try:
                if index_name in index_sql_dict:
                    conn.execute(index_sql_dict[index_name])
                    print(f"  ✅ Đã tạo index: {index_name}")
                else:
                    print(f"  ⚠️  Không tìm thấy định nghĩa index: {index_name}")
            except Exception as e:
                print(f"  ❌ Lỗi tạo index {index_name}: {e}")

        conn.commit()

        print("\n✅ Hoàn thành migrate database!")
        print("\n📋 Kiểm tra các bảng:")

        # Hiển thị danh sách bảng
        all_tables = db.get_all_tables()
        financial_tables_in_db = [t for t in all_tables if t in financial_tables]

        print(f"\n  Tổng số bảng trong database: {len(all_tables)}")
        print(f"  Số bảng báo cáo tài chính: {len(financial_tables_in_db)}")

        if financial_tables_in_db:
            print(f"\n  Các bảng báo cáo tài chính:")
            for table in financial_tables_in_db:
                # Đếm số bản ghi
                count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                print(f"    - {table}: {count:,} bản ghi")
        else:
            print("\n  ⚠️  Chưa có bảng báo cáo tài chính nào trong database")

    print("\n🎉 Database đã sẵn sàng sử dụng!")


if __name__ == "__main__":
    try:
        migrate_financial_reports_tables()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy thao tác bởi người dùng")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
