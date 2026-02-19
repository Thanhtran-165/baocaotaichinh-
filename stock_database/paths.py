from __future__ import annotations

import os
from pathlib import Path


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_db_path() -> Path:
    env = os.getenv("VIETNAM_STOCK_DB_PATH") or os.getenv("VSW_DB_PATH")
    if env:
        return Path(env).expanduser().resolve()
    return project_root() / "vietnam_stocks.db"


def default_logs_dir() -> Path:
    return project_root() / "logs"

