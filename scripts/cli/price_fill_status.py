#!/usr/bin/env python3
"""
Check background status + estimate remaining time for `fill_price_history.py`.
This does not require listing processes (it reads lock/state files under logs/).
"""

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stock_database.price_fill_status import estimate_eta, load_status  # noqa: E402


def main() -> int:
    st = load_status()
    if not st.lock and not st.state:
        print(f"NO RUN FILES under: {st.logs_dir}")
        print("Expected (when running): price_fill.lock, price_fill_state.json, price_fill.log")
        return 1

    print(f"logs_dir: {st.logs_dir}")
    if st.lock:
        print("lock:", json.dumps(st.lock, ensure_ascii=False))
    else:
        print("lock: (missing)")

    if st.state:
        eta = estimate_eta(st.state)
        print("state:", json.dumps({k: st.state.get(k) for k in ("mode", "db_path", "start_date", "end_date", "current_symbol")}, ensure_ascii=False))
        print("progress:", json.dumps(eta, ensure_ascii=False))
    else:
        print("state: (missing)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

