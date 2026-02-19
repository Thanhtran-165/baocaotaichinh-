#!/usr/bin/env python3
"""
Quick test script - Load báo cáo tài chính cho 1 symbol
Chạy từ bất kỳ đâu
"""

from pathlib import Path
import sys

# Add parent directory to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
from stock_database.paths import default_db_path

print('🚀 Quick Test - Load Báo Cáo Tài Chính')
print('=' * 50)

with StockDatabase(str(default_db_path())) as db:
    # Test với VCB
    print('\n📊 Loading VCB financial reports...')

    try:
        results = db.update_all_financial_reports('VCB', period='year')

        total = sum(results.values())
        print(f'\n✅ Thành công! {total} records đã được load')

        for report_type, count in results.items():
            print(f'   - {report_type}: {count} records')

        print('\n📊 Sample data:')
        balance = db.get_balance_sheet('VCB').head(1)
        print(f'\nBalance Sheet (2024):')
        print(balance[['year', 'total_assets', 'total_equity_and_liabilities']].to_string())

        print('\n' + '=' * 50)
        print('🎉 TEST THÀNH CÔNG!')
        print('\n💡 Bây giờ bạn có thể chạy:')
        print('   python3 scripts/cli/update_financial_reports.py')

    except Exception as e:
        print(f'\n❌ Lỗi: {e}')
        import traceback
        traceback.print_exc()
