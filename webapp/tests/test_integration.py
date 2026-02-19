"""
Integration Tests - Full Pipeline Testing

Tests the complete analysis pipeline from database fetch to final output.

Pipeline Steps:
1. Fetch data from database
2. Compute metrics
3. Reconcile (detect deltas)
4. Risk analysis
5. Validate output

Author: QA Team
Version: 1.0.0
Date: 2026-02-16
"""

import pytest
import sys
import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.core_analysis import CoreAnalysisEngine
from analysis.risk_analysis import RiskAnalysisEngine
from analysis.reconciliation import reconcile_metric, reconcile_all_metrics


class TestFullPipeline:
    """Test the complete analysis pipeline."""

    @pytest.fixture
    def sample_db(self, tmp_path):
        """Create a sample in-memory database for testing."""
        db_path = tmp_path / "test.db"

        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Create tables
        cursor.execute("""
            CREATE TABLE income_statement (
                symbol TEXT,
                year INTEGER,
                quarter INTEGER,
                revenue REAL,
                net_revenue REAL,
                net_profit_parent_company REAL,
                net_income REAL,
                gross_profit REAL,
                operating_profit REAL,
                cost_of_goods_sold REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE balance_sheet (
                symbol TEXT,
                year INTEGER,
                quarter INTEGER,
                total_assets REAL,
                total_equity REAL,
                total_liabilities REAL,
                current_assets REAL,
                current_liabilities REAL,
                inventory REAL,
                retained_earnings REAL,
                non_current_assets REAL,
                shares_outstanding REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE cash_flow_statement (
                symbol TEXT,
                year INTEGER,
                quarter INTEGER,
                operating_cash_flow REAL,
                capital_expenditure REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE financial_ratios (
                symbol TEXT,
                year INTEGER,
                quarter INTEGER,
                roe REAL,
                roa REAL,
                net_profit_margin REAL,
                gross_margin REAL,
                current_ratio REAL,
                debt_to_equity REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE stock_price_history (
                symbol TEXT,
                time DATE,
                close REAL,
                high REAL,
                low REAL,
                volume REAL
            )
        """)

        # Insert sample data for FPT
        cursor.execute("""
            INSERT INTO income_statement
            (symbol, year, quarter, revenue, net_revenue, net_profit_parent_company,
             net_income, gross_profit, operating_profit, cost_of_goods_sold)
            VALUES ('FPT', 2024, 5, 36000000000000, 35000000000000, 9188000000000,
                    9188000000000, 15000000000000, 13000000000000, 20000000000000)
        """)

        cursor.execute("""
            INSERT INTO balance_sheet
            (symbol, year, quarter, total_assets, total_equity, total_liabilities,
             current_assets, current_liabilities, inventory, retained_earnings,
             non_current_assets, shares_outstanding)
            VALUES ('FPT', 2024, 5, 50000000000000, 32668000000000, 17332000000000,
                    25000000000000, 12000000000000, 3000000000000, 20000000000000,
                    25000000000000, 1000000000)
        """)

        cursor.execute("""
            INSERT INTO cash_flow_statement
            (symbol, year, quarter, operating_cash_flow, capital_expenditure)
            VALUES ('FPT', 2024, 5, 11000000000000, -2000000000000)
        """)

        cursor.execute("""
            INSERT INTO financial_ratios
            (symbol, year, quarter, roe, roa, net_profit_margin, gross_margin,
             current_ratio, debt_to_equity)
            VALUES ('FPT', 2024, 5, 0.2813, 0.1838, 0.2625, 0.4286, 2.0833, 0.5304)
        """)

        # Insert price history for risk analysis
        base_date = datetime(2024, 1, 1)
        for i in range(30):
            date = base_date.replace(day=1 + i)
            cursor.execute("""
                INSERT INTO stock_price_history (symbol, time, close, high, low)
                VALUES (?, ?, ?, ?, ?)
            """, ('FPT', date.strftime('%Y-%m-%d'), 100.0 + i, 105.0 + i, 95.0 + i))

        conn.commit()
        conn.close()

        return db_path

    def test_pipeline_end_to_end(self, sample_db):
        """Test complete pipeline from fetch to output."""
        # Step 1: Fetch data from database
        conn = sqlite3.connect(str(sample_db))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get financial data
        cursor.execute("""
            SELECT * FROM income_statement
            WHERE symbol = 'FPT' AND year = 2024
        """)
        income_row = cursor.fetchone()
        income_statement = dict(income_row) if income_row else {}

        cursor.execute("""
            SELECT * FROM balance_sheet
            WHERE symbol = 'FPT' AND year = 2024
        """)
        balance_row = cursor.fetchone()
        balance_sheet = dict(balance_row) if balance_row else {}

        cursor.execute("""
            SELECT * FROM cash_flow_statement
            WHERE symbol = 'FPT' AND year = 2024
        """)
        cashflow_row = cursor.fetchone()
        cash_flow = dict(cashflow_row) if cashflow_row else {}

        # Get financial ratios
        cursor.execute("""
            SELECT * FROM financial_ratios
            WHERE symbol = 'FPT' AND year = 2024
        """)
        ratios_row = cursor.fetchone()
        financial_ratios = dict(ratios_row) if ratios_row else {}

        # Get price history
        cursor.execute("""
            SELECT time, close, high, low FROM stock_price_history
            WHERE symbol = 'FPT'
            ORDER BY time ASC
        """)
        price_history = [dict(row) for row in cursor.fetchall()]

        conn.close()

        # Step 2: Compute metrics using CoreAnalysisEngine
        financial_ratios_for_engine = {
            'roe': financial_ratios.get('roe'),
            'roa': financial_ratios.get('roa')
        }

        engine = CoreAnalysisEngine(
            financial_ratios_for_engine,
            balance_sheet,
            income_statement,
            cash_flow
        )

        # Calculate key metrics
        ccc_result = engine.calculate_working_capital_efficiency()
        fcf_result = engine.calculate_cash_flow_quality_score()
        z_score_result = engine.calculate_altman_z_score(market_cap=80000000000000)
        f_score_result = engine.calculate_piotroski_f_score()

        # Step 3: Reconcile metrics
        roe_reconciliation = reconcile_metric('FPT', 2024, 'roe', sample_db)
        roa_reconciliation = reconcile_metric('FPT', 2024, 'roa', sample_db)

        # Step 4: Risk analysis
        risk_engine = RiskAnalysisEngine(price_history)
        volatility_result = risk_engine.calculate_volatility()
        beta_result = risk_engine.calculate_beta()  # Will be PENDING (no market data)

        # Step 5: Validate output completeness
        # Check CoreAnalysisEngine results
        assert 'ccc' in ccc_result
        assert 'dso' in ccc_result
        assert 'dio' in ccc_result
        assert 'dpo' in ccc_result
        assert 'rating' in ccc_result

        assert 'fcf_to_net_income' in fcf_result
        assert 'ocf_to_net_income' in fcf_result
        assert 'overall_score' in fcf_result

        assert 'z_score' in z_score_result
        assert 'rating' in z_score_result
        assert 'components' in z_score_result

        assert 'score' in f_score_result
        assert 'rating' in f_score_result
        assert 'details' in f_score_result

        # Check Reconciliation results
        assert roe_reconciliation['symbol'] == 'FPT'
        assert roe_reconciliation['year'] == 2024
        assert roe_reconciliation['metric'] == 'roe'
        assert 'computed' in roe_reconciliation
        assert 'provided' in roe_reconciliation
        assert 'status' in roe_reconciliation
        assert 'delta_pct' in roe_reconciliation

        # Check Risk Analysis results
        assert volatility_result['status'] == 'OK'  # 30 days of data
        assert 'value' in volatility_result
        assert 'annualized_volatility_pct' in volatility_result

        assert beta_result['status'] == 'PENDING_MARKET_DATA'  # No VNINDEX data

        # Step 6: Validate data quality
        # All key fields should be present and valid
        assert income_statement.get('net_profit_parent_company') is not None
        assert income_statement.get('net_profit_parent_company') > 0
        assert balance_sheet.get('total_equity') is not None
        assert balance_sheet.get('total_equity') > 0
        assert balance_sheet.get('total_assets') is not None
        assert balance_sheet.get('total_assets') > 0

        # Step 7: Validate business logic
        # ROE should be reasonable
        roe_computed = roe_reconciliation['computed']
        assert 0.1 <= roe_computed <= 0.5  # 10-50% is reasonable

        # ROA should be reasonable
        roa_computed = roa_reconciliation['computed']
        assert 0.05 <= roa_computed <= 0.3  # 5-30% is reasonable

    def test_pipeline_with_missing_data(self, sample_db):
        """Test pipeline handles missing data gracefully."""
        # Insert incomplete data
        conn = sqlite3.connect(str(sample_db))
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO income_statement (symbol, year, quarter, revenue)
            VALUES ('TEST', 2024, 5, 1000000000000)
        """)

        cursor.execute("""
            INSERT INTO balance_sheet (symbol, year, quarter, total_assets)
            VALUES ('TEST', 2024, 5, 5000000000000)
        """)

        conn.commit()
        conn.close()

        # Run pipeline
        conn = sqlite3.connect(str(sample_db))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM income_statement WHERE symbol = 'TEST'")
        income_statement = dict(cursor.fetchone())

        cursor.execute("SELECT * FROM balance_sheet WHERE symbol = 'TEST'")
        balance_sheet = dict(cursor.fetchone())

        conn.close()

        # Create engine with incomplete data
        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})

        # Should handle gracefully
        ccc_result = engine.calculate_working_capital_efficiency()
        assert ccc_result['rating'] == 'Không đủ dữ liệu'

        z_score_result = engine.calculate_altman_z_score()
        assert z_score_result['rating'] == 'Không đủ dữ liệu'

    def test_pipeline_reconciliation_all_metrics(self, sample_db):
        """Test reconciliation of all metrics."""
        # Reconcile all metrics for FPT
        result = reconcile_all_metrics('FPT', 2024, sample_db)

        assert result['symbol'] == 'FPT'
        assert result['year'] == 2024
        assert 'metrics' in result
        assert 'summary' in result

        # Check summary
        summary = result['summary']
        assert 'total' in summary
        assert 'ok' in summary
        assert 'warn' in summary
        assert 'fail' in summary

        # All metrics should have required fields
        for metric_result in result['metrics']:
            assert 'metric' in metric_result
            assert 'status' in metric_result
            assert 'computed' in metric_result or metric_result['status'] == 'MISSING_INPUT'
            assert 'provided' in metric_result or metric_result['status'] == 'MISSING_INPUT'

    def test_pipeline_output_structure(self, sample_db):
        """Test that pipeline output has correct structure."""
        # Fetch data
        conn = sqlite3.connect(str(sample_db))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM income_statement WHERE symbol = 'FPT'")
        income_statement = dict(cursor.fetchone())

        cursor.execute("SELECT * FROM balance_sheet WHERE symbol = 'FPT'")
        balance_sheet = dict(cursor.fetchone())

        cursor.execute("SELECT * FROM cash_flow_statement WHERE symbol = 'FPT'")
        cash_flow = dict(cursor.fetchone())

        cursor.execute("SELECT * FROM financial_ratios WHERE symbol = 'FPT'")
        financial_ratios = dict(cursor.fetchone())

        conn.close()

        # Create engine
        engine = CoreAnalysisEngine(
            financial_ratios,
            balance_sheet,
            income_statement,
            cash_flow
        )

        # Get all analysis results
        results = {
            'working_capital': engine.calculate_working_capital_efficiency(),
            'cash_flow': engine.calculate_cash_flow_quality_score(),
            'altman_z': engine.calculate_altman_z_score(market_cap=80000000000000),
            'piotroski_f': engine.calculate_piotroski_f_score()
        }

        # Validate structure
        for analysis_name, analysis_result in results.items():
            assert isinstance(analysis_result, dict), f"{analysis_name} should return dict"

            # All results should have status or rating
            assert 'status' in analysis_result or 'rating' in analysis_result, \
                f"{analysis_name} missing status/rating"

            # Check for None values in critical fields
            for key, value in analysis_result.items():
                if key in ['rating', 'vietnamese_rating', 'english_rating', 'status']:
                    assert value is not None, f"{analysis_name}.{key} should not be None"

    def test_pipeline_data_types(self, sample_db):
        """Test that pipeline returns correct data types."""
        # Fetch and compute
        conn = sqlite3.connect(str(sample_db))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM income_statement WHERE symbol = 'FPT'")
        income_statement = dict(cursor.fetchone())

        cursor.execute("SELECT * FROM balance_sheet WHERE symbol = 'FPT'")
        balance_sheet = dict(cursor.fetchone())

        conn.close()

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        ccc_result = engine.calculate_working_capital_efficiency()

        # Check data types
        assert isinstance(ccc_result, dict)
        assert isinstance(ccc_result.get('rating'), str)
        assert isinstance(ccc_result.get('dso'), (float, type(None)))
        assert isinstance(ccc_result.get('dio'), (float, type(None)))
        assert isinstance(ccc_result.get('dpo'), (float, type(None)))
        assert isinstance(ccc_result.get('ccc'), (float, type(None)))

    def test_pipeline_error_handling(self, sample_db):
        """Test pipeline handles errors gracefully."""
        # Test with empty data
        engine = CoreAnalysisEngine({}, {}, {}, {})

        # Should not crash
        ccc_result = engine.calculate_working_capital_efficiency()
        assert ccc_result['rating'] == 'Không đủ dữ liệu'

        z_score_result = engine.calculate_altman_z_score()
        assert z_score_result['rating'] == 'Không đủ dữ liệu'

        f_score_result = engine.calculate_piotroski_f_score()
        assert f_score_result['rating'] == 'Không đủ dữ liệu'


class TestPipelineRealWorldScenarios:
    """Test pipeline with real-world scenarios."""

    def test_pipeline_profitable_company(self, tmp_path):
        """Test pipeline with a profitable company scenario."""
        db_path = tmp_path / "profitable.db"

        # Create database with profitable company data
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE income_statement (
                symbol TEXT, year INTEGER, quarter INTEGER,
                net_profit_parent_company REAL, net_revenue REAL
            )
        """)

        cursor.execute("""
            CREATE TABLE balance_sheet (
                symbol TEXT, year INTEGER, quarter INTEGER,
                total_equity REAL, total_assets REAL
            )
        """)

        # Insert profitable company data
        cursor.execute("""
            INSERT INTO income_statement VALUES ('PROF', 2024, 5, 5000000000000, 50000000000000)
        """)
        cursor.execute("""
            INSERT INTO balance_sheet VALUES ('PROF', 2024, 5, 30000000000000, 80000000000000)
        """)

        conn.commit()
        conn.close()

        # Reconcile ROE
        result = reconcile_metric('PROF', 2024, 'roe', db_path)

        assert result['computed'] is not None
        assert result['computed'] > 0.10  # ROE > 10%
        assert result['status'] == 'MISSING_INPUT'  # No provided value to compare

    def test_pipeline_loss_making_company(self, tmp_path):
        """Test pipeline with a loss-making company scenario."""
        db_path = tmp_path / "loss.db"

        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE income_statement (
                symbol TEXT, year INTEGER, quarter INTEGER,
                net_profit_parent_company REAL, net_revenue REAL
            )
        """)

        cursor.execute("""
            CREATE TABLE balance_sheet (
                symbol TEXT, year INTEGER, quarter INTEGER,
                total_equity REAL, total_assets REAL
            )
        """)

        # Insert loss-making company data
        cursor.execute("""
            INSERT INTO income_statement VALUES ('LOSS', 2024, 5, -2000000000000, 30000000000000)
        """)
        cursor.execute("""
            INSERT INTO balance_sheet VALUES ('LOSS', 2024, 5, 20000000000000, 60000000000000)
        """)

        conn.commit()
        conn.close()

        # Reconcile ROE
        result = reconcile_metric('LOSS', 2024, 'roe', db_path)

        assert result['computed'] is not None
        assert result['computed'] < 0  # Negative ROE

    def test_pipeline_high_leverage_company(self, tmp_path):
        """Test pipeline with high leverage company."""
        db_path = tmp_path / "leverage.db"

        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE balance_sheet (
                symbol TEXT, year INTEGER, quarter INTEGER,
                total_equity REAL, total_liabilities REAL
            )
        """)

        # High debt company: Debt/Equity = 3.0
        cursor.execute("""
            INSERT INTO balance_sheet VALUES ('DEBT', 2024, 5, 10000000000000, 30000000000000)
        """)

        conn.commit()
        conn.close()

        # Reconcile D/E
        result = reconcile_metric('DEBT', 2024, 'debt_to_equity', db_path)

        assert result['computed'] is not None
        assert result['computed'] >= 2.0  # High leverage


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
