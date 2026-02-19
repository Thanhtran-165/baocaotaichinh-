"""
Script CLEANUP delisted stocks khỏi database
CHỈ CHẠY KHI BẠN CHẮC CHẮN - SẼ XÓA DỮ LIỆU!
"""

import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3
import pandas as pd
from typing import Optional
from stock_database.paths import default_db_path

def cleanup_delisted_stocks(db_path: Optional[str] = None, dry_run: bool = True):
    """
    Xóa cổ phiếu delisted và toàn bộ related data

    Args:
        db_path: Đường dẫn database
        dry_run: True = chỉ xem, không xóa | False = thực sự xóa
    """

    resolved_db_path = str(default_db_path() if not db_path else db_path)
    conn = sqlite3.connect(resolved_db_path)
    conn.row_factory = sqlite3.Row  # Để trả về dict-like rows

    print("=" * 70)
    print("🧹 CLEANUP DELISTED STOCKS")
    print("=" * 70)

    # ==================== STEP 1: CHECK CURRENT STATE ====================
    print("\n📊 STEP 1: KIỂM TRA TRẠNG THÁI HIỆN TẠI")

    # Check delisted stocks
    delisted_stocks = pd.read_sql_query('''
        SELECT ticker, organ_name, status
        FROM stocks
        WHERE status = 'delisted'
        ORDER BY ticker
    ''', conn)

    if delisted_stocks.empty:
        print("✅ Không có cổ phiếu delisted nào trong database!")
        conn.close()
        return

    print(f"\n📋 Tìm thấy {len(delisted_stocks)} cổ phiếu delisted:")
    print(delisted_stocks.to_string(index=False))

    # Tạo placeholders string cho IN clause
    delisted_tickers = tuple(delisted_stocks['ticker'].tolist())
    placeholders = ','.join('?' for _ in delisted_tickers)

    # Check related data counts
    print(f"\n📊 DỮ LIỆU LIÊN QUAN CẦN XÓA:")

    # Check stock price history
    price_count = conn.execute(
        f'SELECT COUNT(*) as count FROM stock_price_history WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Stock price history: {price_count:,} bản ghi")

    # Check company overview
    overview_count = conn.execute(
        f'SELECT COUNT(*) as count FROM company_overview WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Company overview: {overview_count} bản ghi")

    # Check shareholders
    shareholders_count = conn.execute(
        f'SELECT COUNT(*) as count FROM shareholders WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Shareholders: {shareholders_count} bản ghi")

    # Check officers
    officers_count = conn.execute(
        f'SELECT COUNT(*) as count FROM officers WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Officers: {officers_count} bản ghi")

    # Check subsidiaries
    subsidiaries_count = conn.execute(
        f'SELECT COUNT(*) as count FROM subsidiaries WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Subsidiaries: {subsidiaries_count} bản ghi")

    # Check events
    events_count = conn.execute(
        f'SELECT COUNT(*) as count FROM events WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Events: {events_count} bản ghi")

    # Check news
    news_count = conn.execute(
        f'SELECT COUNT(*) as count FROM news WHERE symbol IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - News: {news_count} bản ghi")

    # Check stock_exchange
    exchange_count = conn.execute(
        f'SELECT COUNT(*) as count FROM stock_exchange WHERE ticker IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Stock exchange: {exchange_count} bản ghi")

    # Check stock_index
    index_count = conn.execute(
        f'SELECT COUNT(*) as count FROM stock_index WHERE ticker IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Stock index: {index_count} bản ghi")

    # Check stock_industry
    industry_count = conn.execute(
        f'SELECT COUNT(*) as count FROM stock_industry WHERE ticker IN ({placeholders})',
        delisted_tickers
    ).fetchone()['count']
    print(f"  - Stock industry: {industry_count} bản ghi")

    total_related = (price_count + overview_count + shareholders_count +
                    officers_count + subsidiaries_count + events_count +
                    news_count + exchange_count + index_count + industry_count)

    print(f"\n📊 TỔNG CỘNG: {total_related:,} bản ghi liên quan sẽ bị xóa")

    # ==================== STEP 2: CONFIRMATION ====================
    if dry_run:
        print("\n" + "=" * 70)
        print("⚠️  DRY RUN MODE - CHỈ XEM, KHÔNG XÓA THỰC")
        print("=" * 70)
        print("\n💡 Để thực sự xóa, chạy lại với dry_run=False")
        conn.close()
        return

    print("\n" + "=" * 70)
    print("⚠️  WARNING - SẼ XÓA DỮ LIỆU THỰC SỰ!")
    print("=" * 70)
    print(f"  - {len(delisted_stocks)} cổ phiếu delisted")
    print(f"  - {total_related:,} bản ghi liên quan")
    print("\n❌ HÀNH ĐỘNG KHÔNG THỂ HOÀN TÁC!")

    confirm = input("\nBạn có CHẮC CHẮN muốn xóa? (yes/NO): ").strip().lower()

    if confirm not in ['yes', 'y']:
        print("\n❌ Đã hủy tác vụ")
        conn.close()
        return

    # ==================== STEP 3: DELETE ====================
    print("\n🗑️  STEP 3: BẮT ĐẦU XÓA...")

    try:
        # Start transaction
        conn.execute("BEGIN TRANSACTION")

        # Delete from child tables first (foreign key constraints)

        # 1. Stock price history
        print(f"  ⏳ Xóa stock_price_history...")
        conn.execute(
            f'DELETE FROM stock_price_history WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {price_count:,} bản ghi stock_price_history")

        # 2. Company overview
        print(f"  ⏳ Xóa company overview...")
        conn.execute(
            f'DELETE FROM company_overview WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {overview_count} bản ghi company_overview")

        # 3. Shareholders
        print(f"  ⏳ Xóa shareholders...")
        conn.execute(
            f'DELETE FROM shareholders WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {shareholders_count:,} bản ghi shareholders")

        # 4. Officers
        print(f"  ⏳ Xóa officers...")
        conn.execute(
            f'DELETE FROM officers WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {officers_count} bản ghi officers")

        # 5. Subsidiaries
        print(f"  ⏳ Xóa subsidiaries...")
        conn.execute(
            f'DELETE FROM subsidiaries WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {subsidiaries_count} bản ghi subsidiaries")

        # 6. Events
        print(f"  ⏳ Xóa events...")
        conn.execute(
            f'DELETE FROM events WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {events_count} bản ghi events")

        # 7. News
        print(f"  ⏳ Xóa news...")
        conn.execute(
            f'DELETE FROM news WHERE symbol IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {news_count} bản ghi news")

        # 8. Stock exchange mapping
        print(f"  ⏳ Xóa stock_exchange mapping...")
        conn.execute(
            f'DELETE FROM stock_exchange WHERE ticker IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {exchange_count} bản ghi stock_exchange")

        # 9. Stock index mapping
        print(f"  ⏳ Xóa stock_index mapping...")
        conn.execute(
            f'DELETE FROM stock_index WHERE ticker IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {index_count} bản ghi stock_index")

        # 10. Stock industry mapping
        print(f"  ⏳ Xóa stock_industry mapping...")
        conn.execute(
            f'DELETE FROM stock_industry WHERE ticker IN ({placeholders})',
            delisted_tickers
        )
        print(f"  ✅ Đã xóa {industry_count} bản ghi stock_industry")

        # 11. Finally, delete from stocks table
        print(f"  ⏳ Xóa delisted stocks...")
        conn.execute(
            "DELETE FROM stocks WHERE status = 'delisted'"
        )
        print(f"  ✅ Đã xóa {len(delisted_stocks)} cổ phiếu delisted")

        # Commit transaction
        conn.commit()

        print("\n" + "=" * 70)
        print("✅ HOÀN TẤT CLEANUP!")
        print("=" * 70)

        # Verify results
        print("\n📊 KIỂM TRA SAU KHI XÓA:")
        remaining_stocks = conn.execute(
            'SELECT COUNT(*) as count FROM stocks'
        ).fetchone()['count']
        print(f"  - Cổ phiếu còn lại: {remaining_stocks}")

        remaining_listed = conn.execute(
            "SELECT COUNT(*) as count FROM stocks WHERE status = 'listed'"
        ).fetchone()['count']
        print(f"  - Trong đó listed: {remaining_listed}")

        remaining_delisted = conn.execute(
            "SELECT COUNT(*) as count FROM stocks WHERE status = 'delisted'"
        ).fetchone()['count']
        print(f"  - Trong đó delisted: {remaining_delisted}")

        if remaining_delisted == 0:
            print("\n✅ Tất cả delisted stocks đã được xóa!")
        else:
            print(f"\n⚠️  Vẫn còn {remaining_delisted} delisted stocks (có thể lỗi)")

    except Exception as e:
        conn.rollback()
        print(f"\n❌ LỖI: {e}")
        print("🔄 Đã rollback transaction - Database không bị thay đổi")

    finally:
        conn.close()


if __name__ == "__main__":
    import sys

    print("🧹 CLEANUP DELISTED STOCKS TOOL")
    print("=" * 70)

    # Default: dry run (chỉ xem)
    dry_run = True

    if len(sys.argv) > 1:
        if sys.argv[1] == '--confirm':
            dry_run = False
            print("⚠️  CONFIRM MODE - SẼ XÓA THỰC!")
        else:
            print("Usage:")
            print("  python3 scripts/cli/cleanup_delisted_stocks.py         # Dry run (chỉ xem)")
            print("  python3 scripts/cli/cleanup_delisted_stocks.py --confirm  # Thực sự xóa")
            sys.exit(1)

    # Database path (use default unless overridden via args/env)
    db_path = str(default_db_path())

    # Check if database exists
    if not Path(db_path).exists():
        print(f"❌ Không tìm thấy database: {db_path}")
        sys.exit(1)

    # Run cleanup
    cleanup_delisted_stocks(db_path=db_path, dry_run=dry_run)

    if dry_run:
        print("\n" + "=" * 70)
        print("💡 Để thực sự xóa, chạy:")
        print("   python3 scripts/cli/cleanup_delisted_stocks.py --confirm")
        print("=" * 70)
