from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from .paths import default_logs_dir


def _parse_iso(ts: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(str(ts).strip())
    except Exception:
        return None


def _fmt_secs(s: float) -> str:
    s = max(0.0, float(s))
    if s < 90:
        return f"{s:.0f}s"
    m = s / 60.0
    if m < 90:
        return f"{m:.0f}m"
    h = m / 60.0
    if h < 48:
        return f"{h:.1f}h"
    d = h / 24.0
    return f"{d:.1f}d"


@dataclass(frozen=True)
class Status:
    lock: Optional[Dict[str, Any]]
    state: Optional[Dict[str, Any]]
    logs_dir: Path


def load_status(*, logs_dir: Optional[Path] = None) -> Status:
    logs = logs_dir or default_logs_dir()
    lock_p = logs / "price_fill.lock"
    state_p = logs / "price_fill_state.json"

    lock = None
    if lock_p.is_file():
        try:
            lock = json.loads(lock_p.read_text(encoding="utf-8"))
        except Exception:
            lock = {"_raw": lock_p.read_text(encoding="utf-8", errors="replace")}

    state = None
    if state_p.is_file():
        try:
            state = json.loads(state_p.read_text(encoding="utf-8"))
        except Exception:
            state = {"_raw": state_p.read_text(encoding="utf-8", errors="replace")}

    return Status(lock=lock, state=state, logs_dir=logs)


def estimate_eta(state: Dict[str, Any]) -> Dict[str, Any]:
    started = _parse_iso(state.get("started_at") or "") if isinstance(state, dict) else None
    updated = _parse_iso(state.get("updated_at") or "") if isinstance(state, dict) else None
    prog = (state.get("progress") or {}) if isinstance(state, dict) else {}
    done = int(prog.get("done") or 0)
    remaining = int(prog.get("remaining") or 0)

    now = datetime.now()
    if started is None or done <= 0 or remaining <= 0:
        return {
            "elapsed": _fmt_secs((now - started).total_seconds()) if started else None,
            "eta": None,
            "avg_per_symbol": None,
            "done": done,
            "remaining": remaining,
            "started_at": started.isoformat(timespec="seconds") if started else None,
            "updated_at": updated.isoformat(timespec="seconds") if updated else None,
        }

    elapsed_s = (now - started).total_seconds()
    avg_s = elapsed_s / max(1, done)
    eta_s = avg_s * remaining
    return {
        "elapsed": _fmt_secs(elapsed_s),
        "avg_per_symbol": _fmt_secs(avg_s),
        "eta": _fmt_secs(eta_s),
        "done": done,
        "remaining": remaining,
        "started_at": started.isoformat(timespec="seconds"),
        "updated_at": updated.isoformat(timespec="seconds") if updated else None,
    }


