from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional, Tuple
from urllib.parse import quote


@dataclass(frozen=True)
class TableRow:
    year: int
    quarter: Optional[int]
    period: str
    source: Optional[str]
    updated_at: Optional[str]
    values: Dict[str, Any]
    selected_row_id: Optional[int] = None
    candidate_source: Optional[str] = None
    candidate_count: Optional[int] = None
    selection_reason: Optional[str] = None
    fallback_used: Optional[bool] = None


def _sqlite_ro_uri(db_path: Path) -> str:
    return f"file:{quote(str(db_path))}?mode=ro"


@contextmanager
def connect(db_path: Path) -> Iterator[sqlite3.Connection]:
    conn: Optional[sqlite3.Connection] = None
    try:
        try:
            conn = sqlite3.connect(_sqlite_ro_uri(db_path), uri=True)
        except sqlite3.OperationalError:
            conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        yield conn
    finally:
        if conn is not None:
            conn.close()


def fetch_all(conn: sqlite3.Connection, query: str, params: Tuple[Any, ...]) -> List[Dict[str, Any]]:
    cur = conn.execute(query, params)
    return [dict(r) for r in cur.fetchall()]


def fetch_one(conn: sqlite3.Connection, query: str, params: Tuple[Any, ...]) -> Optional[Dict[str, Any]]:
    cur = conn.execute(query, params)
    row = cur.fetchone()
    return dict(row) if row is not None else None


def search_symbols(conn: sqlite3.Connection, q: str, limit: int = 20) -> List[Dict[str, Any]]:
    q = (q or "").strip().upper()
    like_ticker = f"{q}%"
    like_name = f"%{q}%"
    return fetch_all(
        conn,
        """
        SELECT
            s.ticker,
            s.organ_name,
            GROUP_CONCAT(DISTINCT se.exchange) AS exchanges
        FROM stocks s
        LEFT JOIN stock_exchange se ON se.ticker = s.ticker
        WHERE LENGTH(s.ticker) = 3
          AND s.ticker GLOB '[A-Z][A-Z][A-Z]'
          AND (
                s.ticker LIKE ?
             OR UPPER(COALESCE(s.organ_name, '')) LIKE ?
          )
        GROUP BY s.ticker
        ORDER BY s.ticker
        LIMIT ?
        """,
        (like_ticker, like_name, limit),
    )


def get_symbol_meta(conn: sqlite3.Connection, symbol: str) -> Optional[Dict[str, Any]]:
    symbol = symbol.strip().upper()
    return fetch_one(
        conn,
        """
        SELECT
            s.ticker,
            s.organ_name,
            MAX(si.icb_code) AS icb_code,
            MAX(si.icb_name3) AS icb_name3,
            MAX(si.icb_name4) AS icb_name4,
            GROUP_CONCAT(DISTINCT se.exchange) AS exchanges
        FROM stocks s
        LEFT JOIN stock_industry si ON si.ticker = s.ticker
        LEFT JOIN stock_exchange se ON se.ticker = s.ticker
        WHERE s.ticker = ?
        GROUP BY s.ticker
        """,
        (symbol,),
    )


def get_available_periods(conn: sqlite3.Connection, symbol: str) -> Dict[str, Any]:
    symbol = symbol.strip().upper()
    rows = fetch_all(
        conn,
        """
        SELECT DISTINCT year, quarter FROM income_statement WHERE symbol = ?
        UNION
        SELECT DISTINCT year, quarter FROM balance_sheet WHERE symbol = ?
        UNION
        SELECT DISTINCT year, quarter FROM cash_flow_statement WHERE symbol = ?
        UNION
        SELECT DISTINCT year, quarter FROM financial_ratios WHERE symbol = ?
        ORDER BY year DESC, quarter DESC
        """,
        (symbol, symbol, symbol, symbol),
    )

    years: List[int] = []
    yearly_years: List[int] = []
    quarterly_by_year: Dict[int, List[int]] = {}

    for r in rows:
        year = r.get("year")
        quarter = r.get("quarter")
        if year is None:
            continue
        if year not in years:
            years.append(year)
        if quarter is None or quarter == 5:
            if year not in yearly_years:
                yearly_years.append(year)
            continue
        if 1 <= int(quarter) <= 4:
            quarterly_by_year.setdefault(year, [])
            if int(quarter) not in quarterly_by_year[year]:
                quarterly_by_year[year].append(int(quarter))

    for y in quarterly_by_year:
        quarterly_by_year[y].sort()

    return {"years": years, "yearly_years": yearly_years, "quarterly_by_year": quarterly_by_year}


def _yearly_quarter_condition() -> str:
    return "(quarter IS NULL OR quarter = 5)"


def get_latest_row(
    conn: sqlite3.Connection,
    table: str,
    symbol: str,
    metric_ids: Iterable[str],
    *,
    year: Optional[int],
    quarter: Optional[int],
) -> Optional[TableRow]:
    symbol = symbol.strip().upper()
    metric_list = [m for m in metric_ids]
    columns = ", ".join([f'"{c}"' for c in metric_list])

    if quarter is None:
        qcond = _yearly_quarter_condition()
        qparams: Tuple[Any, ...] = ()
    else:
        qcond = "quarter = ?"
        qparams = (quarter,)

    if year is None:
        row = fetch_one(
            conn,
            f"SELECT MAX(year) AS year FROM {table} WHERE symbol = ? AND {qcond}",
            (symbol,) + qparams,
        )
        if not row or row.get("year") is None:
            return None
        year = int(row["year"])

    # Academic fix: statement tables have many duplicated annual candidates where quarter IS NULL.
    # Use deterministic annual selection heuristics instead of "latest updated row", otherwise the UI/series
    # can silently display a quarterly-like snapshot as "annual".
    if quarter is None and table in {"income_statement", "balance_sheet", "cash_flow_statement"}:
        try:
            from .analysis.annual_selector import (
                get_financial_ratios_annual,
                select_balance_sheet_annual,
                select_balance_sheet_annual_with_provenance,
                select_cash_flow_annual,
                select_cash_flow_annual_with_provenance,
                select_income_statement_annual,
                select_income_statement_annual_with_provenance,
            )

            picked: Optional[Dict[str, Any]] = None
            meta: Dict[str, Any] = {}
            if table == "income_statement":
                picked, meta = select_income_statement_annual_with_provenance(conn, symbol, year)
                picked = picked or None
            elif table == "balance_sheet":
                ratios_row = get_financial_ratios_annual(conn, symbol, year) or {}
                picked, meta = select_balance_sheet_annual_with_provenance(conn, symbol, year, financial_ratios_row=ratios_row)
                picked = picked or None
            else:
                ratios_row = get_financial_ratios_annual(conn, symbol, year) or {}
                bs_row = select_balance_sheet_annual(conn, symbol, year, financial_ratios_row=ratios_row) or {}
                picked, meta = select_cash_flow_annual_with_provenance(conn, symbol, year, balance_sheet_row=bs_row)
                picked = picked or None

            if not picked:
                return None

            period = str(picked.get("period") or "")
            row_year = int(picked.get("year") or year)
            row_quarter = picked.get("quarter")
            row_quarter = int(row_quarter) if row_quarter is not None else None
            source = picked.get("source")
            updated_at = picked.get("updated_at")
            values = {m: picked.get(m) for m in metric_list}
            return TableRow(
                year=row_year,
                quarter=row_quarter,
                period=period,
                source=source,
                updated_at=updated_at,
                values=values,
                selected_row_id=meta.get("selected_row_id"),
                candidate_source=meta.get("candidate_source"),
                candidate_count=meta.get("candidate_count"),
                selection_reason=meta.get("selection_reason"),
                fallback_used=meta.get("fallback_used"),
            )
        except Exception:
            # Fall back to legacy SQL selection below.
            pass

    select_cols = f"period, year, quarter, source, updated_at{(', ' + columns) if columns else ''}"
    data = fetch_one(
        conn,
        f"""
        SELECT {select_cols}
        FROM {table}
        WHERE symbol = ?
          AND year = ?
          AND {qcond}
        ORDER BY COALESCE(updated_at, created_at) DESC
        LIMIT 1
        """,
        (symbol, year) + qparams,
    )
    if not data:
        return None

    period = str(data.get("period") or "")
    row_year = int(data.get("year") or year)
    row_quarter = data.get("quarter")
    row_quarter = int(row_quarter) if row_quarter is not None else None
    source = data.get("source")
    updated_at = data.get("updated_at")

    values = {m: data.get(m) for m in metric_list}
    return TableRow(year=row_year, quarter=row_quarter, period=period, source=source, updated_at=updated_at, values=values)


def get_metric_series(
    conn: sqlite3.Connection,
    table: str,
    symbol: str,
    metric_id: str,
    *,
    period: str = "yearly",
    year_from: Optional[int] = None,
    year_to: Optional[int] = None,
) -> List[Dict[str, Any]]:
    symbol = symbol.strip().upper()
    metric_id = metric_id.strip()

    # Academic fix: statement tables contain many duplicated annual candidates where quarter IS NULL.
    # For yearly series, emit exactly 1 point per year using deterministic annual selection.
    if period == "yearly" and table in {"income_statement", "balance_sheet", "cash_flow_statement"}:
        try:
            cur = conn.cursor()
            # Prefer annual candidates; if missing, allow Q4 year-end snapshot as fallback.
            where = ["symbol = ?", "(quarter IS NULL OR quarter = 4)"]
            params: List[Any] = [symbol]
            if year_from is not None:
                where.append("year >= ?")
                params.append(int(year_from))
            if year_to is not None:
                where.append("year <= ?")
                params.append(int(year_to))
            where_sql = " AND ".join(where)

            cur.execute(
                f"""
                SELECT DISTINCT year
                FROM {table}
                WHERE {where_sql}
                ORDER BY year ASC
                """,
                tuple(params),
            )
            years = [int(r[0]) for r in cur.fetchall() if r and r[0] is not None]

            from .analysis.annual_selector import (
                get_financial_ratios_annual,
                select_balance_sheet_annual,
                select_cash_flow_annual,
                select_income_statement_annual,
            )

            out: List[Dict[str, Any]] = []
            for y in years:
                picked: Optional[Dict[str, Any]] = None
                if table == "income_statement":
                    picked = select_income_statement_annual(conn, symbol, y) or None
                elif table == "balance_sheet":
                    ratios_row = get_financial_ratios_annual(conn, symbol, y) or {}
                    picked = select_balance_sheet_annual(conn, symbol, y, financial_ratios_row=ratios_row) or None
                else:
                    ratios_row = get_financial_ratios_annual(conn, symbol, y) or {}
                    bs_row = select_balance_sheet_annual(conn, symbol, y, financial_ratios_row=ratios_row) or {}
                    picked = select_cash_flow_annual(conn, symbol, y, balance_sheet_row=bs_row) or None

                value = picked.get(metric_id) if picked else None
                out.append({"year": int(y), "quarter": None, "label": f"{y}", "value": value})
            return out
        except Exception:
            # Fall back to legacy SQL series below.
            pass

    where = ["symbol = ?"]
    params: List[Any] = [symbol]

    if period == "yearly":
        where.append(_yearly_quarter_condition())
    elif period == "quarterly":
        where.append("quarter IS NOT NULL AND quarter BETWEEN 1 AND 4")
    else:
        raise ValueError("period must be 'yearly' or 'quarterly'")

    if year_from is not None:
        where.append("year >= ?")
        params.append(int(year_from))
    if year_to is not None:
        where.append("year <= ?")
        params.append(int(year_to))

    where_sql = " AND ".join(where)
    rows = fetch_all(
        conn,
        f"""
        SELECT year, quarter, period, "{metric_id}" AS value
        FROM {table}
        WHERE {where_sql}
        ORDER BY year ASC, quarter ASC
        """,
        tuple(params),
    )

    out: List[Dict[str, Any]] = []
    for r in rows:
        y = r.get("year")
        q = r.get("quarter")
        val = r.get("value")
        if y is None:
            continue
        label = f"{y}" if (q is None or int(q) == 5) else f"{y}Q{int(q)}"
        out.append({"year": int(y), "quarter": int(q) if q is not None else None, "label": label, "value": val})
    return out


def get_price_series(
    conn: sqlite3.Connection,
    symbol: str,
    *,
    days: int = 120,
) -> List[Dict[str, Any]]:
    symbol = symbol.strip().upper()
    days = max(5, min(int(days), 1000))
    rows = fetch_all(
        conn,
        """
        SELECT time, close
        FROM stock_price_history
        WHERE symbol = ?
        ORDER BY time DESC
        LIMIT ?
        """,
        (symbol, days),
    )
    rows.reverse()
    return [{"time": r.get("time"), "close": r.get("close")} for r in rows]
