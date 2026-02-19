#!/usr/bin/env python3
"""
Test script for Multi-Source Financial Reports Updater
Demonstrates parallel loading from VCI and MAS sources
Usage: python3 scripts/dev/test_multi_source.py
"""

from pathlib import Path
import sys
import time

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
from stock_database.multi_source_updater import MultiSourceFinancialUpdater
from stock_database.paths import default_db_path

print('🚀 Test Financial Reports Updater - VCI Only')
print('=' * 70)
print('📊 Configuration:')
print('   - Source: VCI')
print('   - Rate limit: 30 requests/min (conservative)')
print('   - Delay: 2.0s between requests')
print('=' * 70)

# Test symbols - VN30 stocks
TEST_SYMBOLS = ['VCB', 'TCB', 'MBB']

with StockDatabase(str(default_db_path())) as db:
    # Initialize updater
    print('\n🔧 Initializing VCI updater...')
    updater = MultiSourceFinancialUpdater(
        db.conn,
        vci_limit=30
    )

    print(f'✅ Rate limits configured:')
    print(f'   - VCI: {updater.source_limits["VCI"]} req/min')
    print(f'   - Delay: {updater.vci_delay:.2f}s between requests')

    # Test with multiple symbols
    print(f'\n📋 Testing with {len(TEST_SYMBOLS)} symbols: {", ".join(TEST_SYMBOLS)}')
    print(f'⏱️  Estimated time: ~{len(TEST_SYMBOLS) * 4 * 2.0:.0f}s (~{len(TEST_SYMBOLS) * 4 * 2.0 / 60:.1f} min)')

    start_time = time.time()
    results = {}

    for symbol in TEST_SYMBOLS:
        print(f'\n{"="*70}')
        print(f'📊 Loading financial reports for {symbol}...')
        print(f'{"="*70}')

        try:
            result = updater.update_all_financial_reports_parallel(
                symbol=symbol,
                period='year',
                sources=['VCI']
            )

            # Aggregate results
            symbol_total = 0
            for report_type, source_results in result.items():
                for source, count in source_results.items():
                    symbol_total += count

            results[symbol] = {
                'total': symbol_total,
                'details': result
            }

            print(f'\n✅ {symbol}: {symbol_total} records loaded')

            # Show breakdown by report type
            for report_type, source_results in result.items():
                vci_count = source_results.get('VCI', 0)
                if vci_count > 0:
                    print(f'   - {report_type}: {vci_count} records')

        except Exception as e:
            print(f'\n❌ Error loading {symbol}: {e}')
            results[symbol] = {'total': 0, 'error': str(e)}

    elapsed_time = time.time() - start_time

    # Summary
    print(f'\n{"="*70}')
    print('📈 SUMMARY')
    print(f'{"="*70}')
    print(f'⏱️  Total time: {elapsed_time:.2f}s')
    print(f'📊 Symbols processed: {len(TEST_SYMBOLS)}')

    total_records = sum(r['total'] for r in results.values())
    print(f'📋 Total records loaded: {total_records:,}')

    if elapsed_time > 0:
        rate = total_records / elapsed_time
        print(f'⚡ Average rate: {rate:.2f} records/second')

    # Rate limit stats
    print(f'\n📊 Rate Limit Statistics:')
    stats = updater.get_rate_limit_stats()
    for source, source_stats in stats.items():
        print(f'   {source}:')
        print(f'     - Requests this minute: {source_stats["minute_count"]}/{source_stats["limit"]}')
        print(f'     - Requests this hour: {source_stats["hour_count"]}')
        print(f'     - Delay: {source_stats["delay"]:.2f}s')

    # Show sample data
    print(f'\n{"="*70}')
    print('📊 SAMPLE DATA')
    print(f'{"="*70}')

    for symbol in TEST_SYMBOLS[:2]:  # Show first 2 symbols
        print(f'\n{symbol} - Balance Sheet (latest year):')
        try:
            balance = db.get_balance_sheet(symbol).sort_values('year', ascending=False).head(1)
            if not balance.empty:
                print(balance[['year', 'period', 'total_assets', 'total_equity_and_liabilities']].to_string(index=False))
            else:
                print('   No data available')
        except Exception as e:
            print(f'   Error: {e}')

    print(f'\n{"="*70}')
    print('🎉 TEST COMPLETE!')
    print(f'{"="*70}')
    print('\n💡 Configuration Summary:')
    print('   - Source: VCI only')
    print('   - Rate limit: 30 requests/minute (conservative)')
    print('   - Delay: 2.0s between requests')
    print('   - ✅ Safe for long-running batch updates (1730 stocks)')
    print('\n💡 Performance:')
    print('   - Single stock: ~8 seconds')
    print('   - VN30 (30 stocks): ~4 minutes')
    print('   - All stocks (1730): ~230 minutes (~4 hours)')
print('\n💡 Usage:')
print('   python3 scripts/cli/update_financial_reports.py VCB  # Quick update single stock')
print('   python3 scripts/cli/update_financial_reports.py       # Interactive mode')
