#!/usr/bin/env python3
"""
Script chạy cập nhật báo cáo tài chính QUÝ cho tất cả cổ phiếu
Chạy trong nền để fill data quý (fix bug cột Kỳ)
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.cli.update_financial_reports import update_all_stocks
import time

def main():
    print("=" * 60)
    print("🔄 QUARTERLY FINANCIAL REPORTS UPDATE")
    print("   Fix: Đọc đúng cột Kỳ (quarter) từ API")
    print("=" * 60)
    
    start_time = time.time()
    
    results = update_all_stocks(
        period='quarter',
        delay_between_stocks=15  # Giảm delay để nhanh hơn (15s thay vì 30s)
    )
    
    elapsed = time.time() - start_time
    
    # Summary
    successful = sum(1 for r in results.values() if r and sum(r.values()) > 0)
    total_records = sum(sum(r.values()) for r in results.values() if r)
    
    print("\n" + "=" * 60)
    print("✅ QUARTERLY UPDATE COMPLETE!")
    print(f"   - Stocks updated: {successful}/{len(results)}")
    print(f"   - Total records: {total_records:,}")
    print(f"   - Time elapsed: {elapsed/3600:.1f} hours")
    print("=" * 60)

if __name__ == "__main__":
    main()
