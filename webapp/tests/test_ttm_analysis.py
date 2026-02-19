import sys
from pathlib import Path

import pytest

# Add parent directory to path to import webapp.analysis
sys.path.insert(0, str(Path(__file__).parent.parent))


def _create_schema(conn):
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE income_statement (
            symbol TEXT,
            year INTEGER,
            quarter INTEGER,
            net_revenue REAL,
            revenue REAL,
            gross_profit REAL,
            operating_profit REAL,
            profit_before_tax REAL,
            corporate_income_tax REAL,
            net_profit_parent_company REAL,
            net_profit REAL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE balance_sheet (
            symbol TEXT,
            year INTEGER,
            quarter INTEGER,
            total_assets REAL,
            equity_total REAL,
            liabilities_total REAL,
            asset_current REAL,
            liabilities_current REAL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE cash_flow_statement (
            symbol TEXT,
            year INTEGER,
            quarter INTEGER,
            net_cash_from_operating_activities REAL,
            purchase_purchase_fixed_assets REAL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE financial_ratios (
            symbol TEXT,
            year INTEGER,
            quarter INTEGER,
            eps_vnd REAL,
            price_to_earnings REAL,
            price_to_book REAL,
            market_cap_billions REAL
        )
        """
    )
    conn.commit()


def test_ttm_ok_full_8_quarters(tmp_path):
    import sqlite3
    from analysis.ttm_analysis import analyze_ttm_fundamentals

    db_path = tmp_path / "ttm_ok.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    _create_schema(conn)

    cur = conn.cursor()

    # 2024 quarterly
    rev_2024 = [100, 110, 120, 130]
    np_2024 = [10, 11, 12, 13]
    # 2025 quarterly
    rev_2025 = [140, 150, 160, 170]
    np_2025 = [14, 15, 16, 17]

    def insert_is(year, quarter, rev, np):
        cur.execute(
            """
            INSERT INTO income_statement
            (symbol, year, quarter, net_revenue, revenue, gross_profit, operating_profit,
             profit_before_tax, corporate_income_tax, net_profit_parent_company, net_profit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("AAA", year, quarter, float(rev), float(rev), float(rev) * 0.4, float(rev) * 0.2,
             float(np) / 0.8, float(np) * 0.2, float(np), float(np)),
        )

    for q, (rev, np) in enumerate(zip(rev_2024, np_2024), start=1):
        insert_is(2024, q, rev, np)
    for q, (rev, np) in enumerate(zip(rev_2025, np_2025), start=1):
        insert_is(2025, q, rev, np)

    # Balance sheet snapshots: begin (2024Q4) and end (2025Q4)
    cur.execute(
        """
        INSERT INTO balance_sheet (symbol, year, quarter, total_assets, equity_total, liabilities_total, asset_current, liabilities_current)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        ("AAA", 2024, 4, 1000.0, 400.0, 600.0, 300.0, 200.0),
    )
    cur.execute(
        """
        INSERT INTO balance_sheet (symbol, year, quarter, total_assets, equity_total, liabilities_total, asset_current, liabilities_current)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        ("AAA", 2025, 4, 1200.0, 450.0, 750.0, 320.0, 210.0),
    )

    # Cash flow quarterly (2025Q1..Q4) for CFO/CapEx/FCF
    for q, np in enumerate(np_2025, start=1):
        cfo = float(np) * 1.2
        capex = -float(np) * 0.5
        cur.execute(
            """
            INSERT INTO cash_flow_statement (symbol, year, quarter, net_cash_from_operating_activities, purchase_purchase_fixed_assets)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("AAA", 2025, q, cfo, capex),
        )

    # Financial ratios EPS (2025Q1..Q4) for EPS TTM proxy + valuation snapshot
    eps_2025 = [500, 550, 600, 650]
    for q, eps in enumerate(eps_2025, start=1):
        cur.execute(
            """
            INSERT INTO financial_ratios (symbol, year, quarter, eps_vnd, price_to_earnings, price_to_book, market_cap_billions)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("AAA", 2025, q, float(eps), 12.0 + q, 1.8, 100.0),
        )

    conn.commit()
    conn.close()

    result = analyze_ttm_fundamentals(db_path=db_path, symbol="AAA", year=2025, quarter=4)

    assert result["status"] == "OK"
    assert result["period"]["period_type"] == "TTM"
    assert result["period"]["as_of_period"] == "TTM as of Q4 2025"

    # TTM sums (2025Q1..Q4)
    assert result["ttm"]["revenue"] == pytest.approx(sum(rev_2025), rel=1e-9)
    assert result["ttm"]["net_profit"] == pytest.approx(sum(np_2025), rel=1e-9)

    # Quarter YoY (Q4 2025 vs Q4 2024)
    expected_rev_q_yoy = (170.0 / 130.0) - 1
    assert result["growth"]["quarter_yoy"]["revenue"] == pytest.approx(expected_rev_q_yoy, rel=1e-9)

    # TTM YoY (2025 vs 2024)
    expected_rev_ttm_yoy = (sum(rev_2025) / sum(rev_2024)) - 1
    assert result["growth"]["ttm_yoy"]["revenue"] == pytest.approx(expected_rev_ttm_yoy, rel=1e-9)

    # TTM ROA/ROE using average assets/equity
    avg_assets = (1200.0 + 1000.0) / 2
    avg_equity = (450.0 + 400.0) / 2
    expected_roa = sum(np_2025) / avg_assets
    expected_roe = sum(np_2025) / avg_equity
    assert result["derived"]["roa_ttm"] == pytest.approx(expected_roa, rel=1e-9)
    assert result["derived"]["roe_ttm"] == pytest.approx(expected_roe, rel=1e-9)

    # EPS TTM proxy (sum of quarterly eps_vnd)
    assert result["ttm"]["eps_ttm_proxy"] == pytest.approx(sum(eps_2025), rel=1e-9)


def test_ttm_pending_insufficient_quarters(tmp_path):
    import sqlite3
    from analysis.ttm_analysis import analyze_ttm_fundamentals

    db_path = tmp_path / "ttm_pending.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    _create_schema(conn)

    cur = conn.cursor()
    # Only 3 quarters
    for q in (1, 2, 3):
        cur.execute(
            """
            INSERT INTO income_statement
            (symbol, year, quarter, net_revenue, revenue, gross_profit, operating_profit,
             profit_before_tax, corporate_income_tax, net_profit_parent_company, net_profit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("AAA", 2025, q, 100.0, 100.0, 40.0, 20.0, 15.0, 3.0, 10.0, 10.0),
        )

    conn.commit()
    conn.close()

    result = analyze_ttm_fundamentals(db_path=db_path, symbol="AAA", year=2025, quarter=3)
    assert result["status"] == "PENDING_QUARTER_DATA"
    assert result["coverage"]["income_statement"]["have"] == 3

