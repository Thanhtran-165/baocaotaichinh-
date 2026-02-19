"""
Sync HOSE index membership + sector members from the main pipeline DB into BCTC DB.

Source (monthly snapshot, produced by the daily driver):
  market_cache/hose_monthly/latest.sqlite

Destination (BCTC):
  vietnam_stocks.db

This script is offline (no network) and safe to re-run:
- Index membership is synced via "replace snapshot" per index_name.
- Sector members are synced via "replace snapshot" per sector_id.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .paths import default_db_path, project_root


logger = logging.getLogger(__name__)


def _connect(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    return con


def _find_default_source_db() -> Optional[Path]:
    """
    Best-effort locate `market_cache/hose_monthly/latest.sqlite` by walking upwards
    from the BCTC project root.
    """
    start = project_root()
    for _ in range(6):
        cand = start.parent / "market_cache" / "hose_monthly" / "latest.sqlite"
        if cand.is_file():
            return cand
        start = start.parent
    return None


def _ensure_dest_tables(dest: sqlite3.Connection) -> None:
    # Sector tables are not part of the original BCTC schema; create lazily.
    dest.execute(
        """
        CREATE TABLE IF NOT EXISTS hose_sectors (
          sector_id INTEGER PRIMARY KEY,
          name TEXT,
          market_cap REAL,
          raw_json TEXT,
          updated_at TEXT DEFAULT (datetime('now'))
        )
        """
    )
    dest.execute(
        """
        CREATE TABLE IF NOT EXISTS hose_sector_members (
          sector_id INTEGER NOT NULL,
          ticker TEXT NOT NULL,
          PRIMARY KEY (sector_id, ticker)
        )
        """
    )
    dest.execute("CREATE INDEX IF NOT EXISTS idx_hose_sector_members_ticker ON hose_sector_members(ticker)")


def _sync_indices(dest: sqlite3.Connection, src: sqlite3.Connection, *, dry_run: bool) -> Dict[str, Any]:
    # Collect distinct index names from HOSE snapshot.
    src_rows = src.execute("SELECT DISTINCT index_name FROM constituents ORDER BY index_name").fetchall()
    index_names = [str(r["index_name"]).strip() for r in src_rows if str(r["index_name"] or "").strip()]
    if not index_names:
        return {"indices": 0, "memberships": 0, "index_names": []}

    # Ensure indices exist in BCTC (minimal fields).
    if not dry_run:
        for name in index_names:
            dest.execute(
                """
                INSERT OR IGNORE INTO indices (index_code, index_name, description, group_name, index_id, sector_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, name, "Synced from HOSE monthly snapshot", "HOSE (synced)", None, None),
            )

    # Replace snapshot membership per index.
    total_pairs = 0
    if not dry_run:
        dest.execute("BEGIN")
    try:
        for name in index_names:
            pairs = src.execute(
                "SELECT code FROM constituents WHERE index_name = ? ORDER BY code",
                (name,),
            ).fetchall()
            tickers = [str(r["code"]).strip().upper() for r in pairs if str(r["code"] or "").strip()]

            if not dry_run:
                dest.execute("DELETE FROM stock_index WHERE index_code = ?", (name,))
                dest.executemany(
                    "INSERT OR IGNORE INTO stock_index (ticker, index_code) VALUES (?, ?)",
                    [(t, name) for t in tickers],
                )
            total_pairs += len(tickers)
        if not dry_run:
            dest.execute("COMMIT")
    except Exception:
        if not dry_run:
            dest.execute("ROLLBACK")
        raise

    return {"indices": len(index_names), "memberships": total_pairs, "index_names": index_names}


def _sync_sectors(dest: sqlite3.Connection, src: sqlite3.Connection, *, dry_run: bool) -> Dict[str, Any]:
    _ensure_dest_tables(dest)

    sectors = src.execute("SELECT id, name, market_cap, raw_json FROM sectors ORDER BY id").fetchall()
    if not sectors:
        return {"sectors": 0, "members": 0}

    members = src.execute("SELECT sector_id, code FROM sector_members ORDER BY sector_id, code").fetchall()
    if not dry_run:
        dest.execute("BEGIN")
    try:
        if not dry_run:
            # Replace all sectors and members (snapshot).
            dest.execute("DELETE FROM hose_sector_members")
            dest.execute("DELETE FROM hose_sectors")

            dest.executemany(
                "INSERT INTO hose_sectors (sector_id, name, market_cap, raw_json, updated_at) VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        int(r["id"]),
                        str(r["name"] or ""),
                        r["market_cap"],
                        r["raw_json"],
                        datetime.now().isoformat(timespec="seconds"),
                    )
                    for r in sectors
                    if r["id"] is not None
                ],
            )

            dest.executemany(
                "INSERT OR IGNORE INTO hose_sector_members (sector_id, ticker) VALUES (?, ?)",
                [
                    (int(r["sector_id"]), str(r["code"]).strip().upper())
                    for r in members
                    if r["sector_id"] is not None and str(r["code"] or "").strip()
                ],
            )
        if not dry_run:
            dest.execute("COMMIT")
    except Exception:
        if not dry_run:
            dest.execute("ROLLBACK")
        raise

    return {"sectors": len(sectors), "members": len(members)}


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Sync HOSE index membership + sector members into BCTC DB.")
    ap.add_argument("--db", default="", help="Path to BCTC vietnam_stocks.db (default: env or BCTC project root).")
    ap.add_argument("--source-db", default="", help="Path to HOSE monthly snapshot sqlite (default: auto-detect market_cache/hose_monthly/latest.sqlite).")
    ap.add_argument("--dry-run", action="store_true", help="Do not modify destination DB.")
    ap.add_argument("--verbose", action="store_true", help="Verbose logging.")
    args = ap.parse_args(list(argv) if argv is not None else None)

    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s", handlers=[logging.StreamHandler(sys.stdout)])

    dest_db = Path(str(args.db).strip()).expanduser() if str(args.db).strip() else default_db_path()
    src_db = Path(str(args.source_db).strip()).expanduser() if str(args.source_db).strip() else (_find_default_source_db() or Path(""))

    if not dest_db.is_file():
        raise SystemExit(f"Destination DB not found: {dest_db}")
    if not src_db.is_file():
        raise SystemExit(
            "Source HOSE monthly DB not found. Pass --source-db or ensure "
            f"{project_root().parent / 'market_cache' / 'hose_monthly' / 'latest.sqlite'} exists."
        )

    logger.info("Dest DB: %s", dest_db)
    logger.info("Source DB: %s", src_db)
    logger.info("Dry-run: %s", bool(args.dry_run))

    with _connect(dest_db) as dest, _connect(src_db) as src:
        idx = _sync_indices(dest, src, dry_run=bool(args.dry_run))
        sec = _sync_sectors(dest, src, dry_run=bool(args.dry_run))

    summary = {"indices": idx, "sectors": sec, "updated_at": datetime.now().isoformat(timespec="seconds")}
    logger.info("Summary: %s", json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

