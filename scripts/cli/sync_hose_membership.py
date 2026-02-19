#!/usr/bin/env python3
"""
Sync HOSE index membership + sector members into BCTC DB (offline).

Usage:
  python3 scripts/cli/sync_hose_membership.py
  python3 scripts/cli/sync_hose_membership.py --dry-run
"""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database.hose_membership_sync import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())

