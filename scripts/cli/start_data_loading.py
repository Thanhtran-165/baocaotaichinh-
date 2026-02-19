"""
CENTRAL HUB - Tất cả lựa chọn tải dữ liệu trong 1 place
Đây là file chính để quản lý tất cả data loading operations
"""

import sys
from pathlib import Path

# Ensure project root is importable (so `stock_database` can be imported when run from anywhere)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
import pandas as pd
from stock_database.paths import default_db_path

def main():
    print("🚀 VIETNAM STOCK DATABASE - DATA LOADING HUB")
    print("=" * 60)

    with StockDatabase(str(default_db_path())) as db:

        # === MAIN MENU ===
        print("\n📋 CHỌN LOẠI DỮ LIỆU CẦN TẢI:")
        print("1. 📊 Thông tin cơ bản (Danh sách cổ phiếu, sàn, chỉ số, ngành)")
        print("2. 📈 Dữ liệu giá lịch sử (Price History)")
        print("3. 🏢 Thông tin doanh nghiệp - STATIC (Overview, Shareholders, Officers, Subsidiaries)")
        print("4. 📰 Events & News - REALTIME (Sự kiện, Tin tức)")
        print("5. ✅ Tất cả Static Data (1 + 3) - Chạy lần đầu hoặc hàng tháng")
        print("6. 🔄 Full Update (Static + Realtime) - Chạy lần đầu")
        print("7. ⚡ Quick Daily Update (Chỉ Realtime data cho symbols có activity)")

        choice = input("\nNhập lựa chọn (1-7): ").strip()

        # ==================== THÔNG TIN CƠ BẢN ====================
        if choice == '1':
            load_basic_info(db)

        # ==================== DỮ LIỆU GIÁ ====================
        elif choice == '2':
            load_price_history(db)

        # ==================== THÔNG TIN DOANH NGHIỆP (STATIC) ====================
        elif choice == '3':
            load_company_info_static(db)

        # ==================== EVENTS & NEWS (REALTIME) ====================
        elif choice == '4':
            load_events_news_realtime(db)

        # ==================== TẤT CẢ STATIC DATA ====================
        elif choice == '5':
            print("\n✅ Tải tất cả Static Data (Basic Info + Company Info)...")
            print("⏱️  Thời gian ước tính: 5-10 phút")

            basic_results = load_basic_info(db, return_results=True)
            company_results = load_company_info_static(db, return_results=True)

            print("\n📊 TỔNG KẾT STATIC DATA:")
            if basic_results:
                for k, v in basic_results.items():
                    print(f"  - {k}: {v:,} bản ghi" if isinstance(v, int) else f"  - {k}: {v}")
            if company_results:
                for k, v in company_results.items():
                    print(f"  - {k}: {v:,} bản ghi" if isinstance(v, int) else f"  - {k}: {v}")

            print("\n💡 Lưu ý: Sau khi hoàn thành, chạy option 4 hoặc 7 để tải Events & News!")

        # ==================== FULL UPDATE (ALL) ====================
        elif choice == '6':
            print("\n🔄 FULL UPDATE - Static + Realtime Data...")
            print("⏱️  Thời gian ước tính: 15-30 phút (tùy số lượng cổ phiếu)")
            confirm = input("Tiếp tục? (y/N): ").strip().lower()

            if confirm == 'y':
                # Basic Info
                print("\n" + "="*60)
                print("📊 BƯỚC 1/4: Thông tin cơ bản")
                print("="*60)
                basic_results = load_basic_info(db, return_results=True)

                # Price History
                print("\n" + "="*60)
                print("📈 BƯỚC 2/4: Dữ liệu giá lịch sử")
                print("="*60)
                price_results = load_price_history(db, return_results=True)

                # Company Info (Static)
                print("\n" + "="*60)
                print("🏢 BƯỚC 3/4: Thông tin doanh nghiệp (Static)")
                print("="*60)
                company_results = load_company_info_static(db, return_results=True)

                # Events & News (Realtime)
                print("\n" + "="*60)
                print("📰 BƯỚC 4/4: Events & News (Realtime)")
                print("="*60)
                events_news_results = load_events_news_realtime(db, return_results=True)

                # Final Summary
                print("\n" + "="*60)
                print("🎉 HOÀN TẤT TẤT CẢ DỮ LIỆU")
                print("="*60)
                print("\n📊 TỔNG KẾT:")
                print("Basic Info:")
                if basic_results:
                    for k, v in basic_results.items():
                        print(f"  - {k}: {v:,}")
                print("\nPrice History:")
                if price_results:
                    for k, v in price_results.items():
                        if isinstance(v, dict):
                            total = sum(v.values()) if v else 0
                            print(f"  - {k}: {total:,} bản ghi")
                        else:
                            print(f"  - {k}: {v:,}")
                print("\nCompany Info (Static):")
                if company_results:
                    for k, v in company_results.items():
                        print(f"  - {k}: {v:,}")
                print("\nEvents & News (Realtime):")
                if events_news_results:
                    for k, v in events_news_results.items():
                        print(f"  - {k}: {v:,}")

                print("\n🎉 Database đã sẵn sàng sử dụng!")
            else:
                print("❌ Đã hủy")

        # ==================== QUICK DAILY UPDATE ====================
        elif choice == '7':
            print("\n⚡ QUICK DAILY UPDATE")
            print("Chỉ cập nhật Realtime data (Events + News) cho các symbols có activity gần đây")
            print("⏱️  Thời gian: 2-5 phút")

            events_news_results = load_events_news_realtime(db, quick_mode=True)

            print("\n📊 KẾT QUẢ:")
            if events_news_results:
                for k, v in events_news_results.items():
                    print(f"  - {k}: {v:,} bản ghi")

            print("\n✅ Hoàn thành daily update!")

        else:
            print("❌ Lựa chọn không hợp lệ!")


def load_basic_info(db: StockDatabase, return_results: bool = False):
    """Load thông tin cơ bản"""
    print("\n🔄 Đang tải thông tin cơ bản...")

    sub_choice = input("\nChọn phạm vi (1=Tất cả, 2=Theo sàn, Enter=Skip): ").strip()

    results = {}
    if sub_choice == '1':
        results = db.update_all_data()
    elif sub_choice == '2':
        exchange = input("Nhập mã sàn (HOSE/HNX/UPCOM): ").strip().upper()
        results = db.update_exchanges()
    elif sub_choice == '':
        pass

    if not return_results:
        print("✅ Hoàn thành!")
        for k, v in results.items():
            print(f"  - {k}: {v:,} bản ghi" if isinstance(v, int) else f"  - {k}: {v}")

    return results if return_results else None


def load_price_history(db: StockDatabase, return_results: bool = False):
    """Load dữ liệu giá lịch sử"""
    print("\n🔄 Đang tải dữ liệu giá lịch sử...")

    print("\nChọn loại dữ liệu:")
    print("1. Cổ phiếu")
    print("2. Chỉ số")
    print("3. Cả hai")

    sub_choice = input("Nhập lựa chọn (1-3, Enter=Skip): ").strip()

    results = {}
    if sub_choice == '1':
        # Chọn symbol
        scope = input("Phạm vi (1=Tất cả, 2=VNIndex, 3=Mã cụ thể): ").strip()
        if scope == '1':
            results = db.price_updater.update_all_stocks_price_history()
        elif scope == '2':
            results = db.price_updater.update_stocks_and_price_history()
        elif scope == '3':
            symbol = input("Nhập mã cổ phiếu: ").strip().upper()
            results = db.price_updater.update_symbol_price_history(symbol)

    elif sub_choice == '2':
        results = db.price_updater.update_indices_price_history()

    elif sub_choice == '3':
        results = db.price_updater.update_all_price_history()

    if not return_results:
        print("✅ Hoàn thành!")
        if results:
            for category, data in results.items():
                if isinstance(data, dict):
                    total = sum(data.values()) if data else 0
                    print(f"  - {category}: {total:,} bản ghi")
                else:
                    print(f"  - {category}: {data}")

    return results if return_results else None


def load_company_info_static(db: StockDatabase, return_results: bool = False):
    """Load thông tin doanh nghiệp (Static data)"""
    print("\n🔄 Đang tải thông tin doanh nghiệp (STATIC)...")
    print("   - Overview, Shareholders, Officers, Subsidiaries")

    print("\nChọn loại thông tin:")
    print("1. Tất cả (Overview + Shareholders + Officers + Subsidiaries)")
    print("2. Chỉ Overview")
    print("3. Chỉ Shareholders")
    print("4. Chỉ Officers")
    print("5. Chỉ Subsidiaries")

    info_choice = input("Nhập lựa chọn (1-5, Enter=Skip): ").strip()

    print("\nChọn phạm vi:")
    print("1. Tất cả cổ phiếu đang niêm yết")
    print("2. Một cổ phiếu cụ thể")
    print("3. Theo sàn")
    print("4. Theo chỉ số")

    scope_choice = input("Nhập lựa chọn (1-4): ").strip()

    # Lấy symbols theo scope
    symbols = []
    if scope_choice == '1':
        stocks_df = db.get_listed_stocks()
        if not stocks_df.empty:
            symbols = stocks_df['ticker'].tolist()

    elif scope_choice == '2':
        symbol = input("Nhập mã cổ phiếu: ").strip().upper()
        symbols = [symbol]

    elif scope_choice == '3':
        exchange = input("Nhập mã sàn (HOSE/HNX/UPCOM): ").strip().upper()
        stocks_df = db.get_stocks_by_exchange(exchange)
        if not stocks_df.empty:
            symbols = stocks_df['ticker'].tolist()

    elif scope_choice == '4':
        index_code = input("Nhập mã chỉ số (VN30/VN100/HNX30): ").strip().upper()
        stocks_df = db.get_stocks_by_index(index_code)
        if not stocks_df.empty:
            symbols = stocks_df['ticker'].tolist()

    if not symbols:
        print("❌ Không có cổ phiếu nào để cập nhật!")
        return None if return_results else None

    # Cập nhật theo lựa chọn
    results = {}
    total_results = {
        'overview': 0,
        'shareholders': 0,
        'officers': 0,
        'subsidiaries': 0
    }

    for i, symbol in enumerate(symbols):
        try:
            if info_choice == '1':
                result = db.company_updater.update_all_company_info(symbol)
                results[symbol] = result
                for k, v in result.items():
                    total_results[k] += v
            elif info_choice == '2':
                count = db.company_updater.update_company_overview(symbol)
                total_results['overview'] += count
            elif info_choice == '3':
                count = db.company_updater.update_shareholders(symbol)
                total_results['shareholders'] += count
            elif info_choice == '4':
                count = db.company_updater.update_officers(symbol)
                total_results['officers'] += count
            elif info_choice == '5':
                count = db.company_updater.update_subsidiaries(symbol)
                total_results['subsidiaries'] += count
        except Exception as e:
            print(f"❌ Lỗi {symbol}: {e}")

    if not return_results:
        print("✅ Hoàn thành!")
        for k, v in total_results.items():
            print(f"  - {k}: {v:,} bản ghi")

    return total_results if return_results else None


def load_events_news_realtime(db: StockDatabase, quick_mode: bool = False, return_results: bool = False):
    """Load Events & News (Realtime data)"""
    print("\n🔄 Đang tải Events & News (REALTIME)...")

    if quick_mode:
        print("⚡ Quick Mode: Chỉ cập nhật symbols có activity trong 7 ngày qua")
        results = db.events_news_updater.update_recent_symbols(days=7)
    else:
        print("\nChọn loại thông tin:")
        print("1. Tất cả (Events + News)")
        print("2. Chỉ Events")
        print("3. Chỉ News")

        info_choice = input("Nhập lựa chọn (1-3): ").strip()

        print("\nChọn phạm vi:")
        print("1. Tất cả cổ phiếu đang niêm yết")
        print("2. Symbols có activity trong 7 ngày qua (Recommended)")
        print("3. Một cổ phiếu cụ thể")
        print("4. Theo sàn")
        print("5. Theo chỉ số")

        scope_choice = input("Nhập lựa chọn (1-5): ").strip()

        # Lấy symbols
        symbols = []
        if scope_choice == '1':
            stocks_df = db.get_listed_stocks()
            if not stocks_df.empty:
                symbols = stocks_df['ticker'].tolist()
        elif scope_choice == '2':
            symbols_df = pd.read_sql_query('''
                SELECT DISTINCT symbol FROM events
                WHERE public_date >= date('now', '-7 days')
                UNION
                SELECT DISTINCT symbol FROM news
                WHERE public_date >= strftime('%s', date('now', '-7 days'))
            ''', db.conn)
            if symbols_df.empty:
                stocks_df = db.get_listed_stocks()
                symbols = stocks_df['ticker'].tolist()
            else:
                symbols = symbols_df['symbol'].tolist()
        elif scope_choice == '3':
            symbol = input("Nhập mã cổ phiếu: ").strip().upper()
            symbols = [symbol]
        elif scope_choice == '4':
            exchange = input("Nhập mã sàn (HOSE/HNX/UPCOM): ").strip().upper()
            stocks_df = db.get_stocks_by_exchange(exchange)
            if not stocks_df.empty:
                symbols = stocks_df['ticker'].tolist()
        elif scope_choice == '5':
            index_code = input("Nhập mã chỉ số (VN30/VN100/HNX30): ").strip().upper()
            stocks_df = db.get_stocks_by_index(index_code)
            if not stocks_df.empty:
                symbols = stocks_df['ticker'].tolist()

        if not symbols:
            print("❌ Không có cổ phiếu nào!")
            return None if return_results else None

        # Cập nhật
        results = {'events': 0, 'news': 0}

        for symbol in symbols:
            try:
                if info_choice == '1':
                    result = db.events_news_updater.update_all_for_symbol(symbol)
                    results['events'] += result.get('events', 0)
                    results['news'] += result.get('news', 0)
                elif info_choice == '2':
                    count = db.events_news_updater.update_events(symbol)
                    results['events'] += count
                elif info_choice == '3':
                    count = db.events_news_updater.update_news(symbol)
                    results['news'] += count
            except Exception as e:
                print(f"❌ Lỗi {symbol}: {e}")

    if not return_results:
        print("✅ Hoàn thành!")
        for k, v in results.items():
            print(f"  - {k}: {v:,} bản ghi")

    return results if return_results else None


def show_stats(db: StockDatabase):
    """Hiển thị thống kê database"""
    print("\n📊 THỐNG KÊ DATABASE:")
    stats = db.get_database_stats()

    for table, count in stats.items():
        if table != 'last_updates':
            print(f"  - {table}: {count:,} bản ghi")

    # Ví dụ truy vấn
    print("\n💡 Ví dụ truy vấn:")
    stocks = db.get_all_stocks()
    print(f"  - Tổng số cổ phiếu: {len(stocks)}")

    vn30 = db.get_stocks_by_index('VN30')
    print(f"  - Số cổ phiếu VN30: {len(vn30)}")


if __name__ == "__main__":
    try:
        main()

        # Hiển thị thống kê sau khi hoàn thành
        with StockDatabase(str(default_db_path())) as db:
            show_stats(db)

        print("\n🎉 DONE!")
        print("\n💡 Tips:")
        print("  - Lần đầu: Chạy option 6 (Full Update)")
        print("  - Hàng ngày: Chạy option 7 (Quick Daily Update)")
        print("  - Hàng tuần: Chạy option 4 (Events & News) + option 2 (Price)")
        print("  - Hàng tháng: Chạy option 3 (Company Info Static)")

    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy bởi người dùng")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        print("\n💡 Gợi ý:")
        print("1. pip install -r requirements.txt")
        print("2. Kiểm tra kết nối internet")
        print("3. Thử lại sau nếu API lỗi")
