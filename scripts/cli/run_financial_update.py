#!/usr/bin/env python3
"""
Simple launcher - Chạy từ bất kỳ đâu
Usage: python3 scripts/cli/run_financial_update.py
"""

import sys
from pathlib import Path

# Add current directory to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

# Import and run
from scripts.cli.update_financial_reports import main

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy bởi người dùng")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")
