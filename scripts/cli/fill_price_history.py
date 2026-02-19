#!/usr/bin/env python3
"""
Background-friendly price history filler for BCTC.

Usage:
  python3 scripts/cli/fill_price_history.py --mode backfill
  python3 scripts/cli/fill_price_history.py --mode daily --resume
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database.price_history_fill_runner import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())

