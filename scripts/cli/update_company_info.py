#!/usr/bin/env python3
"""
Script wrapper để cập nhật thông tin doanh nghiệp
Cách dùng: python3 scripts/cli/update_company_info.py
"""

import sys
from pathlib import Path

# Ensure project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import và chạy main function
from stock_database.company_info_updater import main

if __name__ == "__main__":
    main()
