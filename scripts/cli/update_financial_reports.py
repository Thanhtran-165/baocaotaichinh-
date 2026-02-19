#!/usr/bin/env python3
"""
Script cập nhật báo cáo tài chính từ vnstock API
Hỗ trợ multi-source loading (VCI, TCBS)

Usage:
    python3 scripts/cli/update_financial_reports.py          # Interactive mode
    python3 scripts/cli/update_financial_reports.py VCB      # Quick update single stock
"""

import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database import StockDatabase
from stock_database.paths import default_db_path
from typing import List, Dict

# Đảm bảo database path đúng
DB_PATH = default_db_path()


def update_single_stock(
    symbol: str,
    period: str = 'year',
    force_update: bool = False,
) -> Dict[str, int]:
    """
    Cập nhật báo cáo tài chính cho một mã cổ phiếu

    Args:
        symbol: Mã cổ phiếu
        period: Kỳ báo cáo ('year' hoặc 'quarter')
        force_update: True để bỏ qua smart-skip (mặc định False)

    Returns:
        Dict[str, int]: Số bản ghi đã cập nhật
    """
    with StockDatabase(str(DB_PATH)) as db:
        results = db.financial_updater.update_all_financial_reports(symbol, period=period, force_update=force_update)
        if "cash_flow" in results and "cash_flow_statement" not in results:
            results["cash_flow_statement"] = results.pop("cash_flow")
        return results


def update_multiple_stocks(
    symbols: List[str],
    period: str = 'year',
    delay_between_stocks: int = 30
) -> Dict[str, Dict[str, int]]:
    """
    Cập nhật báo cáo tài chính cho nhiều mã cổ phiếu

    Args:
        symbols: Danh sách mã cổ phiếu
        period: Kỳ báo cáo ('year' hoặc 'quarter')
        delay_between_stocks: Delay giữa các stock tính bằng giây (mặc định 30)

    Returns:
        Dict[str, Dict[str, int]]: Kết quả cập nhật cho từng mã
    """
    import time as time_module

    results = {}

    with StockDatabase(str(DB_PATH)) as db:
        for i, symbol in enumerate(symbols, 1):
            try:
                print(f"[{i}/{len(symbols)}] Đang cập nhật {symbol}...")

                aggregated = db.financial_updater.update_all_financial_reports(symbol, period=period, force_update=False)
                if "cash_flow" in aggregated and "cash_flow_statement" not in aggregated:
                    aggregated["cash_flow_statement"] = aggregated.pop("cash_flow")

                results[symbol] = aggregated

                total = sum(aggregated.values())
                print(f"✅ {symbol}: {total} records")

                # Delay giữa các stock (trừ stock cuối)
                if i < len(symbols):
                    print(f"⏳ Chờ {delay_between_stocks}s trước stock tiếp theo...")
                    time_module.sleep(delay_between_stocks)

            except Exception as e:
                print(f"❌ Error updating {symbol}: {e}")
                results[symbol] = {}

                # Vẫn delay nếu có lỗi
                if i < len(symbols):
                    time_module.sleep(delay_between_stocks)

    return results


def update_vn30_stocks(
    period: str = 'year',
    delay_between_stocks: int = 30
) -> Dict[str, Dict[str, int]]:
    """
    Cập nhật báo cáo tài chính cho tất cả cổ phiếu VN30

    Args:
        period: Kỳ báo cáo ('year' hoặc 'quarter')
        delay_between_stocks: Delay giữa các stock tính bằng giây (mặc định 30)

    Returns:
        Dict[str, Dict[str, int]]: Kết quả cập nhật
    """
    with StockDatabase(str(DB_PATH)) as db:
        stocks_df = db.get_stocks_by_index('VN30')
        if stocks_df.empty:
            print("❌ Không có dữ liệu cổ phiếu VN30!")
            return {}

        symbols = stocks_df['ticker'].tolist()
        print(f"📋 Đang cập nhật báo cáo tài chính cho {len(symbols)} cổ phiếu VN30...")

        return update_multiple_stocks(symbols, period, delay_between_stocks)


def update_all_stocks(
    period: str = 'year',
    delay_between_stocks: int = 30
) -> Dict[str, Dict[str, int]]:
    """
    Cập nhật báo cáo tài chính cho tất cả cổ phiếu đang niêm yết

    Args:
        period: Kỳ báo cáo ('year' hoặc 'quarter')
        delay_between_stocks: Delay giữa các stock tính bằng giây (mặc định 30)

    Returns:
        Dict[str, Dict[str, int]]: Kết quả cập nhật
    """
    with StockDatabase(str(DB_PATH)) as db:
        stocks_df = db.get_listed_stocks()
        if stocks_df.empty:
            print("❌ Không có cổ phiếu đang niêm yết nào!")
            return {}

        symbols = stocks_df['ticker'].tolist()
        print(f"📋 Đang cập nhật báo cáo tài chính cho {len(symbols)} cổ phiếu...")

        return update_multiple_stocks(symbols, period, delay_between_stocks)


def main():
    """Main function với CLI interface"""
    # Support quick command-line usage: python3 scripts/cli/update_financial_reports.py VCB
    if len(sys.argv) > 1:
        symbol = sys.argv[1].strip().upper()
        print(f"🚀 Quick update: Loading financial reports for {symbol}...")
        try:
            result = update_single_stock(symbol, period='year', force_update=True)
            total = sum(result.values())

            print(f"✅ Loaded {total} records for {symbol}")
            return
        except Exception as e:
            print(f"❌ Error: {e}")
            return

    # Interactive mode
    print("🚀 Script cập nhật báo cáo tài chính")
    print("=" * 50)

    print("\n📊 Nguồn dữ liệu: VCI (vnstock)")
    print("   - Default rate limit: 30 requests/phút (conservative)")
    print("   - Delay giữa các stock: 30s (an toàn tuyệt đối)")

    # Lựa chọn kỳ báo cáo
    print("\n📅 Chọn kỳ báo cáo:")
    print("1. Báo cáo năm (year)")
    print("2. Báo cáo quý (quarter)")

    period_choice = input("Nhập lựa chọn (1-2) [1]: ").strip()
    period = 'quarter' if period_choice == '2' else 'year'

    # Lựa chọn phạm vi
    print("\n🎯 Chọn phạm vi cập nhật:")
    print("1. Một cổ phiếu cụ thể")
    print("2. Danh sách cổ phiếu (cách nhau bằng dấu phẩy)")
    print("3. Cổ phiếu VN30")
    print("4. Tất cả cổ phiếu đang niêm yết")

    scope_choice = input("Nhập lựa chọn (1-4) [1]: ").strip()

    results = {}

    if scope_choice == '2':
        symbols_input = input("Nhập danh sách mã cổ phiếu (cách nhau bằng dấu phẩy): ").strip().upper()
        symbols = [s.strip() for s in symbols_input.split(',') if s.strip()]

        if not symbols:
            print("❌ Không có mã cổ phiếu nào!")
            return

        print(f"\n🔄 Đang cập nhật báo cáo tài chính cho {len(symbols)} cổ phiếu...")
        results = update_multiple_stocks(symbols, period)

    elif scope_choice == '3':
        print("\n🔄 Đang cập nhật báo cáo tài chính cho VN30...")
        results = update_vn30_stocks(period)

    elif scope_choice == '4':
        print("\n⏱️  Ước tính thời gian:")
        print("   - Mỗi stock: ~8s load + 30s delay = ~38s")
        print("   - 1730 stocks: ~1730 × 38s ≈ 18 giờ")

        confirm = input("\n⚠️  Cảnh báo: Việc này sẽ tốn ~18 giờ. Tiếp tục? (y/N): ").strip().lower()
        if confirm == 'y':
            print("\n🔄 Đang cập nhật báo cáo tài chính cho tất cả cổ phiếu...")
            print("💡 Nhấn Ctrl+C để dừng bất cứ lúc nào (đã lưu progress)")
            results = update_all_stocks(period)
        else:
            print("❌ Đã hủy.")
            return

    else:  # scope_choice == '1' hoặc mặc định
        symbol = input("Nhập mã cổ phiếu: ").strip().upper()
        if not symbol:
            print("❌ Vui lòng nhập mã cổ phiếu!")
            return

        print(f"\n🔄 Đang cập nhật báo cáo tài chính cho {symbol}...")
        result = update_single_stock(symbol, period, force_update=False)
        results[symbol] = result

    # Hiển thị kết quả
    print("\n✅ Hoàn thành!")
    print("\n📈 Kết quả:")

    # Tổng hợp kết quả
    total_by_type = {
        'balance_sheet': 0,
        'income_statement': 0,
        'cash_flow_statement': 0,
        'financial_ratios': 0
    }
    successful_symbols = 0

    for symbol, result in results.items():
        if result and sum(result.values()) > 0:
            successful_symbols += 1
            for report_type, count in result.items():
                if report_type in total_by_type:
                    total_by_type[report_type] += count

    print(f"  - Số cổ phiếu cập nhật thành công: {successful_symbols}/{len(results)}")
    print(f"  - Bảng cân đối kế toán: {total_by_type['balance_sheet']:,} bản ghi")
    print(f"  - Báo cáo kết quả kinh doanh: {total_by_type['income_statement']:,} bản ghi")
    print(f"  - Báo cáo lưu chuyển tiền tệ: {total_by_type['cash_flow_statement']:,} bản ghi")
    print(f"  - Chỉ số tài chính: {total_by_type['financial_ratios']:,} bản ghi")

    print(f"\n🎉 Database báo cáo tài chính đã sẵn sàng sử dụng!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy thao tác bởi người dùng")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
        print("\n💡 Gợi ý:")
        print("1. Đảm bảo đã cài đặt thư viện: pip install vnstock")
        print("2. Kiểm tra kết nối internet")
        print("3. Thử lại sau vài phút nếu API bị lỗi")
        sys.exit(1)
