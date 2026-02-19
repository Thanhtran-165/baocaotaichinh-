"""
Backfill + daily fill price history into BCTC database (vietnam_stocks.db).

Goals
-----
- One-time backfill from the earliest quarter that exists in BCTC financial tables
  so price history starts at the same "beginning" as BCTC data.
- Then run daily to append the newest trading day(s).
- Safe to run in background: persistent state file + simple lock file.
- Enforce VNStock/VND rate limits via MultiSourceRateLimiter.
"""

from __future__ import annotations

import argparse
import calendar
import json
import logging
import os
import signal
import sqlite3
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import pandas as pd

from .paths import default_db_path, default_logs_dir
from .rate_limiter import get_rate_limiter

try:
    from vnstock import Quote
except Exception:  # pragma: no cover
    Quote = None  # type: ignore[assignment]


logger = logging.getLogger(__name__)


FINANCIAL_TABLES: Tuple[str, ...] = (
    "financial_ratios",
    "balance_sheet",
    "income_statement",
    "cash_flow_statement",
)


@dataclass(frozen=True)
class YearQuarter:
    year: int
    quarter: int  # 1..4

    def __post_init__(self) -> None:
        if self.quarter < 1 or self.quarter > 4:
            raise ValueError(f"quarter must be 1..4, got {self.quarter}")


def _q_for_min(raw_q: Optional[int]) -> int:
    if raw_q in (None, 0, 5):
        return 1
    q = int(raw_q)
    return 1 if q < 1 else (4 if q > 4 else q)


def _q_for_max(raw_q: Optional[int]) -> int:
    if raw_q in (None, 0, 5):
        return 4
    q = int(raw_q)
    return 1 if q < 1 else (4 if q > 4 else q)


def _quarter_start(yq: YearQuarter) -> date:
    month = (yq.quarter - 1) * 3 + 1
    return date(yq.year, month, 1)


def _quarter_end(yq: YearQuarter) -> date:
    start_month = (yq.quarter - 1) * 3 + 1
    end_month = start_month + 2
    last_day = calendar.monthrange(yq.year, end_month)[1]
    return date(yq.year, end_month, last_day)


def _parse_ymd(s: str) -> date:
    return date.fromisoformat(str(s).strip())


def _fmt_ymd(d: date) -> str:
    return d.isoformat()


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _infer_bctc_min_yq(conn: sqlite3.Connection) -> Optional[YearQuarter]:
    best: Optional[YearQuarter] = None
    for table in FINANCIAL_TABLES:
        try:
            row = conn.execute(
                f"""
                SELECT year AS y, quarter AS q
                FROM {table}
                WHERE year IS NOT NULL
                ORDER BY y ASC, (CASE WHEN q IS NULL OR q IN (0,5) THEN 1 ELSE q END) ASC
                LIMIT 1
                """
            ).fetchone()
        except Exception:
            continue
        if not row or row["y"] is None:
            continue
        y = int(row["y"])
        q = _q_for_min(row["q"])
        cand = YearQuarter(year=y, quarter=q)
        if best is None or (cand.year, cand.quarter) < (best.year, best.quarter):
            best = cand
    return best


def _infer_bctc_max_yq(conn: sqlite3.Connection) -> Optional[YearQuarter]:
    best: Optional[YearQuarter] = None
    for table in FINANCIAL_TABLES:
        try:
            row = conn.execute(
                f"""
                SELECT year AS y, quarter AS q
                FROM {table}
                WHERE year IS NOT NULL
                ORDER BY y DESC, (CASE WHEN q IS NULL OR q IN (0,5) THEN 4 ELSE q END) DESC
                LIMIT 1
                """
            ).fetchone()
        except Exception:
            continue
        if not row or row["y"] is None:
            continue
        y = int(row["y"])
        q = _q_for_max(row["q"])
        cand = YearQuarter(year=y, quarter=q)
        if best is None or (cand.year, cand.quarter) > (best.year, best.quarter):
            best = cand
    return best


def _list_symbols(conn: sqlite3.Connection, *, status: str = "") -> List[str]:
    where = ""
    params: Tuple[Any, ...] = ()
    if status:
        where = "WHERE status = ?"
        params = (status,)
    rows = conn.execute(f"SELECT ticker FROM stocks {where} ORDER BY ticker ASC", params).fetchall()
    out = []
    for r in rows:
        sym = (r["ticker"] or "").strip().upper()
        if sym:
            out.append(sym)
    return out


def _ensure_dirs(*dirs: Path) -> None:
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


def _lock_path(logs_dir: Path) -> Path:
    return logs_dir / "price_fill.lock"


def _state_path(logs_dir: Path) -> Path:
    return logs_dir / "price_fill_state.json"


def _acquire_lock(lock_file: Path, *, force: bool) -> None:
    if lock_file.exists() and not force:
        age_s = time.time() - lock_file.stat().st_mtime
        if age_s < 24 * 3600:
            raise SystemExit(f"Lock exists (another run may be active): {lock_file}")
    payload = {"pid": os.getpid(), "started_at": datetime.now().isoformat(timespec="seconds")}
    lock_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _release_lock(lock_file: Path) -> None:
    try:
        lock_file.unlink(missing_ok=True)  # type: ignore[arg-type]
    except Exception:
        return


def _load_state(path: Path) -> Dict[str, Any]:
    try:
        if not path.is_file():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_state(path: Path, payload: Dict[str, Any]) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _normalize_vnstock_df(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    if df is None or getattr(df, "empty", True):
        return pd.DataFrame(columns=["symbol", "time", "open", "high", "low", "close", "volume"])
    out = df.copy()
    if "time" not in out.columns:
        # Sometimes time may be in index
        if out.index.name:
            out = out.reset_index()
    if "time" not in out.columns:
        raise ValueError("vnstock history dataframe missing 'time'")
    out["symbol"] = symbol
    out["time"] = pd.to_datetime(out["time"], errors="coerce").dt.strftime("%Y-%m-%d")
    # Ensure expected columns exist (vnstock uses open/high/low/close/volume for vnd)
    for col in ("open", "high", "low", "close", "volume"):
        if col not in out.columns:
            out[col] = None
    return out[["symbol", "time", "open", "high", "low", "close", "volume"]]


def _fetch_history(symbol: str, *, start: date, end: date, rpm: int, quote_source: str) -> pd.DataFrame:
    if not Quote:
        raise ImportError("vnstock is required. Install: pip install -r requirements.txt")
    limiter = get_rate_limiter()
    src = (quote_source or "").strip() or "vci"
    limiter.set_rate_limit(src, int(rpm))

    def _is_rate_limited(err: BaseException) -> bool:
        msg = str(err).lower()
        return "rate limit" in msg or "giới hạn" in msg or "limit exceeded" in msg

    # vnstock may print a banner and terminate the process (SystemExit) when rate-limited.
    # We catch that and retry with a cooldown, so the runner can keep running in background.
    max_attempts = 5
    for attempt in range(1, max_attempts + 1):
        try:
            limiter.check_rate_limit(src)
            quote = Quote(symbol=symbol, source=src)
            df = quote.history(start=_fmt_ymd(start), end=_fmt_ymd(end), interval="1D")
            return _normalize_vnstock_df(df, symbol)
        except SystemExit as e:  # pragma: no cover
            if attempt >= max_attempts:
                raise
            logger.warning("[%s] vnstock terminated (likely rate limit). Cooldown then retry (%s/%s).", symbol, attempt, max_attempts)
            time.sleep(20)
            continue
        except Exception as e:
            if _is_rate_limited(e) and attempt < max_attempts:
                logger.warning("[%s] rate-limited. Cooldown then retry (%s/%s): %s", symbol, attempt, max_attempts, e)
                time.sleep(20)
                continue
            raise


def _insert_price_rows(conn: sqlite3.Connection, rows: Sequence[Tuple[Any, ...]]) -> int:
    if not rows:
        return 0
    conn.executemany(
        """
        INSERT OR REPLACE INTO stock_price_history
          (symbol, time, open, high, low, close, volume)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    return len(rows)


def _existing_min_max(conn: sqlite3.Connection, symbol: str) -> Tuple[Optional[date], Optional[date]]:
    row = conn.execute(
        "SELECT MIN(time) AS min_t, MAX(time) AS max_t FROM stock_price_history WHERE symbol = ?",
        (symbol,),
    ).fetchone()
    if not row:
        return None, None
    min_s = row["min_t"]
    max_s = row["max_t"]
    return (_parse_ymd(min_s) if min_s else None, _parse_ymd(max_s) if max_s else None)


def _ranges_to_fill(
    *,
    mode: str,
    start_date: date,
    end_date: date,
    existing_min: Optional[date],
    existing_max: Optional[date],
) -> List[Tuple[date, date]]:
    if end_date < start_date:
        return []

    if existing_min is None or existing_max is None:
        return [(start_date, end_date)]

    if mode == "daily":
        if existing_max >= end_date:
            return []
        return [(existing_max + timedelta(days=1), end_date)]

    # backfill mode: fill missing edges only (safe and resume-friendly)
    ranges: List[Tuple[date, date]] = []
    if existing_min > start_date:
        ranges.append((start_date, existing_min - timedelta(days=1)))
    if existing_max < end_date:
        ranges.append((existing_max + timedelta(days=1), end_date))
    return [(a, b) for (a, b) in ranges if b >= a]


class _StopFlag:
    stop = False


def _install_signal_handlers(flag: _StopFlag) -> None:
    def _handler(signum: int, frame: Any) -> None:  # noqa: ARG001
        flag.stop = True
        logger.warning("Received signal %s, will stop after current symbol.", signum)

    for sig in (getattr(signal, "SIGINT", None), getattr(signal, "SIGTERM", None)):
        if sig is not None:
            signal.signal(sig, _handler)


def _setup_logging(logs_dir: Path, *, verbose: bool) -> None:
    _ensure_dirs(logs_dir)
    log_file = logs_dir / "price_fill.log"
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(str(log_file), encoding="utf-8"),
        ],
    )


def run(
    *,
    db_path: Path,
    mode: str,
    start_date: date,
    end_date: date,
    symbols: Sequence[str],
    rpm: int,
    quote_source: str,
    resume: bool,
    state_file: Path,
    sleep_between_symbols: float,
    dry_run: bool,
) -> int:
    state = _load_state(state_file) if resume else {}
    last_ok = (state.get("last_success_symbol") or "").strip().upper() if state else ""
    started_at = datetime.now().isoformat(timespec="seconds")

    flag = _StopFlag()
    _install_signal_handlers(flag)

    symbols_list = [s.strip().upper() for s in symbols if s.strip()]
    if last_ok and last_ok in symbols_list:
        start_idx = symbols_list.index(last_ok) + 1
        symbols_list = symbols_list[start_idx:]

    meta: Dict[str, Any] = {
        "version": 1,
        "mode": mode,
        "db_path": str(db_path),
        "start_date": _fmt_ymd(start_date),
        "end_date": _fmt_ymd(end_date),
        "started_at": started_at,
        "total_symbols_remaining": len(symbols_list),
        "last_success_symbol": state.get("last_success_symbol") if state else None,
        "last_error_symbol": state.get("last_error_symbol") if state else None,
    }
    _save_state(state_file, meta)

    total_rows = 0
    errors = 0

    with _connect(db_path) as conn:
        for i, symbol in enumerate(symbols_list, start=1):
            if flag.stop:
                logger.warning("Stop flag set, exiting before next symbol.")
                break

            existing_min, existing_max = _existing_min_max(conn, symbol)
            ranges = _ranges_to_fill(
                mode=mode,
                start_date=start_date,
                end_date=end_date,
                existing_min=existing_min,
                existing_max=existing_max,
            )

            meta.update(
                {
                    "current_symbol": symbol,
                    "progress": {"done": i - 1, "remaining": len(symbols_list) - (i - 1)},
                    "existing": {
                        "min": existing_min.isoformat() if existing_min else None,
                        "max": existing_max.isoformat() if existing_max else None,
                    },
                    "ranges": [[_fmt_ymd(a), _fmt_ymd(b)] for a, b in ranges],
                    "updated_at": datetime.now().isoformat(timespec="seconds"),
                }
            )
            _save_state(state_file, meta)

            if not ranges:
                logger.info("[%s] up-to-date (min=%s max=%s)", symbol, existing_min, existing_max)
                meta["last_success_symbol"] = symbol
                _save_state(state_file, meta)
                if sleep_between_symbols > 0:
                    time.sleep(float(sleep_between_symbols))
                continue

            if dry_run:
                logger.info("[%s] would fill %s", symbol, ranges)
                meta["last_success_symbol"] = symbol
                _save_state(state_file, meta)
                if sleep_between_symbols > 0:
                    time.sleep(float(sleep_between_symbols))
                continue

            try:
                inserted = 0
                for (a, b) in ranges:
                    logger.info("[%s] fetching %s → %s", symbol, a.isoformat(), b.isoformat())
                    df = _fetch_history(symbol, start=a, end=b, rpm=rpm, quote_source=quote_source)
                    rows = [
                        (
                            r["symbol"],
                            r["time"],
                            r["open"],
                            r["high"],
                            r["low"],
                            r["close"],
                            r["volume"],
                        )
                        for r in df.to_dict(orient="records")
                        if r.get("time")
                    ]
                    with conn:
                        inserted += _insert_price_rows(conn, rows)
                total_rows += inserted
                logger.info("[%s] inserted/updated rows=%s", symbol, inserted)
                meta["last_success_symbol"] = symbol
                meta.pop("last_error_symbol", None)
            except Exception as exc:
                errors += 1
                logger.exception("[%s] failed: %s", symbol, exc)
                meta["last_error_symbol"] = symbol
            finally:
                meta["stats"] = {"total_rows": total_rows, "errors": errors}
                meta["updated_at"] = datetime.now().isoformat(timespec="seconds")
                _save_state(state_file, meta)

            if sleep_between_symbols > 0:
                time.sleep(float(sleep_between_symbols))

    logger.info("Done. total_rows=%s errors=%s state=%s", total_rows, errors, state_file)
    return 0 if errors == 0 else 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Fill BCTC price history (backfill from earliest BCTC quarter, then run daily to append new days)."
    )
    ap.add_argument("--db", default="", help="Path to BCTC vietnam_stocks.db (default: env VSW_DB_PATH/VIETNAM_STOCK_DB_PATH or project root).")
    ap.add_argument(
        "--mode",
        choices=("backfill", "daily"),
        default="backfill",
        help="backfill: fill price range matching BCTC (start=min quarter, end=max quarter end). daily: append missing days up to today.",
    )
    ap.add_argument("--status", default="", help="Optional filter for stocks.status (e.g. listed). Empty = all.")
    ap.add_argument("--symbols", default="", help="Comma-separated symbols to run (overrides stocks table).")
    ap.add_argument("--max-symbols", type=int, default=0, help="Limit number of symbols (useful for testing).")
    ap.add_argument(
        "--rpm",
        type=int,
        default=15,
        help="Requests per minute cap. Without a vnstock API key, provider tiers may be limited (often 20 req/min). Default: 15.",
    )
    ap.add_argument(
        "--quote-source",
        default="vci",
        help="vnstock Quote source (e.g. vci, tcbs, kbs, msn, dnse). Default: vci.",
    )
    ap.add_argument("--resume", action="store_true", help="Resume from last_success_symbol in state file.")
    ap.add_argument("--force", action="store_true", help="Ignore lock file (danger).")
    ap.add_argument("--sleep-between-symbols", type=float, default=0.0, help="Extra sleep seconds between symbols.")
    ap.add_argument("--dry-run", action="store_true", help="Do not fetch/insert, only print planned ranges.")
    ap.add_argument("--verbose", action="store_true", help="Verbose logging.")
    args = ap.parse_args(list(argv) if argv is not None else None)

    db_path = Path(str(args.db).strip()).expanduser() if str(args.db).strip() else default_db_path()
    logs_dir = default_logs_dir()
    _setup_logging(logs_dir, verbose=bool(args.verbose))

    if not db_path.exists():
        raise SystemExit(f"DB not found: {db_path} (set VSW_DB_PATH or pass --db)")

    _ensure_dirs(logs_dir)
    lock_file = _lock_path(logs_dir)
    state_file = _state_path(logs_dir)

    _acquire_lock(lock_file, force=bool(args.force))
    try:
        with _connect(db_path) as conn:
            min_yq = _infer_bctc_min_yq(conn)
            max_yq = _infer_bctc_max_yq(conn)
            if not min_yq or not max_yq:
                raise SystemExit(
                    "Cannot infer BCTC period range (no financial rows found). "
                    "Load financial reports first, or pass an explicit DB with data."
                )

            start_date = _quarter_start(min_yq)
            if str(args.mode).strip().lower() == "backfill":
                end_date = _quarter_end(max_yq)
            else:
                end_date = date.today()

            if str(args.symbols or "").strip():
                symbols = [s.strip().upper() for s in str(args.symbols).split(",") if s.strip()]
            else:
                symbols = _list_symbols(conn, status=str(args.status).strip())

        if args.max_symbols and int(args.max_symbols) > 0:
            symbols = list(symbols)[: int(args.max_symbols)]

        logger.info("Mode=%s db=%s symbols=%s start=%s end=%s", args.mode, db_path, len(symbols), start_date, end_date)
        logger.info("Logs: %s", logs_dir)
        logger.info("State: %s", state_file)

        return run(
            db_path=db_path,
            mode=str(args.mode).strip().lower(),
            start_date=start_date,
            end_date=end_date,
            symbols=symbols,
            rpm=int(args.rpm),
            quote_source=str(args.quote_source or "").strip() or "vci",
            resume=bool(args.resume),
            state_file=state_file,
            sleep_between_symbols=float(args.sleep_between_symbols),
            dry_run=bool(args.dry_run),
        )
    finally:
        _release_lock(lock_file)


if __name__ == "__main__":
    raise SystemExit(main())
