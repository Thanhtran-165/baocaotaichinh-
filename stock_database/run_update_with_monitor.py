#!/usr/bin/env python3
"""
Script chạy Financial Update với Monitor song song
- Tự động start cả update và monitor
- Monitor hiển thị progress real-time
- Tự động cảnh báo nếu có vấn đề
"""

import subprocess
import sys
import time
import os
from pathlib import Path

DEFAULT_LOG_FILE = str(Path(__file__).resolve().parents[1] / "logs" / "financial_update.log")

def run_update():
    """Chạy financial update CLI"""
    print("🚀 Starting Financial Update CLI...")
    print("="*80 + "\n")

    from stock_database.financial_reports_updater import main
    try:
        main()
    except Exception as e:
        print(f"\n❌ Update process error: {e}")
        return False
    return True

def run_monitor(log_file: str = DEFAULT_LOG_FILE):
    """Chạy monitor trong terminal riêng"""
    print(f"📊 Starting Monitor (log file: {log_file})...")
    print("="*80 + "\n")

    from stock_database.monitor_financial_update import FinancialUpdateMonitor

    monitor = FinancialUpdateMonitor(log_file)

    # Đợi log file được tạo
    import time
    max_wait = 10
    waited = 0
    while not Path(log_file).exists() and waited < max_wait:
        print(f"⏳ Waiting for log file... ({waited}/{max_wait}s)")
        time.sleep(1)
        waited += 1

    if not Path(log_file).exists():
        print(f"❌ Log file not found: {log_file}")
        return False

    monitor.monitor_file()
    return True

def run_parallel():
    """Chạy cả 2 process song song"""
    import multiprocessing

    print("🚀 FINANCIAL UPDATE WITH MONITOR")
    print("="*80)
    print("This will run TWO processes:")
    print("  1. Financial Update CLI (main process)")
    print("  2. Monitor (parallel process)")
    print("\nPress Ctrl+C to stop both")
    print("="*80 + "\n")

    # Tạo processes
    update_process = multiprocessing.Process(target=run_update)
    monitor_process = multiprocessing.Process(target=run_monitor)

    try:
        # Start cả 2
        update_process.start()
        time.sleep(2)  # Đợi update start trước

        monitor_process.start()

        # Wait cho cả 2
        update_process.join()
        monitor_process.join()

    except KeyboardInterrupt:
        print("\n\n⚠️  Stopping both processes...")
        update_process.terminate()
        monitor_process.terminate()
        update_process.join()
        monitor_process.join()
        print("✅ Both processes stopped")

def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(description="Run Financial Update with Monitor")
    parser.add_argument(
        "--mode",
        choices=["update", "monitor", "parallel"],
        default="parallel",
        help="Chế độ chạy: update (chỉ update), monitor (chỉ monitor), parallel (cả 2)"
    )
    parser.add_argument(
        "--log-file",
        default=DEFAULT_LOG_FILE,
        help=f"Log file path (default: {DEFAULT_LOG_FILE})"
    )

    args = parser.parse_args()

    if args.mode == "update":
        success = run_update()
        sys.exit(0 if success else 1)

    elif args.mode == "monitor":
        success = run_monitor(args.log_file)
        sys.exit(0 if success else 1)

    else:  # parallel
        run_parallel()

if __name__ == "__main__":
    main()
