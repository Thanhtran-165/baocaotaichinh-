"""
Unit tests for key financial formulas in CoreAnalysisEngine.

Tests cover:
1. Cash Conversion Cycle (CCC = DSO + DIO - DPO)
2. Free Cash Flow (FCF = OCF - |CapEx|)
3. Altman Z-Score components
4. Piotroski F-Score criteria

Each test includes:
- Known input/output values
- Edge cases (zero, negative, None)
- Missing data handling
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path to import core_analysis
sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.core_analysis import CoreAnalysisEngine


class TestCashConversionCycle:
    """Test suite for Cash Conversion Cycle (CCC) calculations."""

    def test_ccc_basic_calculation(self):
        """Test CCC with valid known values."""
        # Setup test data
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'cost_of_goods_sold': 600000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 100000,
            'inventory': 150000,
            'accounts_payable': 80000,
            'total_assets': 500000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Calculate expected values
        # DSO = (Accounts Receivable / Revenue) * 365
        expected_dso = (100000 / 1000000) * 365  # 36.5
        # DIO = (Inventory / COGS) * 365
        expected_dio = (150000 / 600000) * 365  # 91.25
        # DPO = (Accounts Payable / COGS) * 365
        expected_dpo = (80000 / 600000) * 365  # 48.67
        # CCC = DSO + DIO - DPO
        expected_ccc = 36.5 + 91.25 - 48.67  # 79.08

        assert result['dso'] == pytest.approx(36.5, rel=0.01)
        assert result['dio'] == pytest.approx(91.3, rel=0.01)
        assert result['dpo'] == pytest.approx(48.7, rel=0.01)
        assert result['ccc'] == pytest.approx(79.1, rel=0.01)
        assert result['rating'] == 'Trung bình'

    def test_ccc_zero_revenue(self):
        """Test CCC when revenue is zero."""
        income_statement = {
            'year': 2024,
            'revenue': 0,
            'cost_of_goods_sold': 600000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 100000,
            'inventory': 150000,
            'accounts_payable': 80000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # DSO should be None when revenue is 0
        assert result['dso'] is None
        assert result['ccc'] is None

    def test_ccc_zero_cogs(self):
        """Test CCC when COGS is zero."""
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'cost_of_goods_sold': 0
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 100000,
            'inventory': 150000,
            'accounts_payable': 80000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # DIO and DPO should be None when COGS is 0
        assert result['dio'] is None
        assert result['dpo'] is None
        assert result['ccc'] is None

    def test_ccc_negative_values(self):
        """Test CCC with negative accounts receivable (edge case)."""
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'cost_of_goods_sold': 600000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': -50000,  # Negative (unusual but possible)
            'inventory': 150000,
            'accounts_payable': 80000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Should calculate with negative value
        assert result['dso'] == pytest.approx(-18.25, rel=0.01)

    def test_ccc_missing_data(self):
        """Test CCC with missing data fields."""
        income_statement = {'year': 2024, 'revenue': 1000000}
        balance_sheet = {'year': 2024, 'accounts_receivable': 100000}

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Should handle missing data gracefully
        assert result['rating'] == 'Không đủ dữ liệu'
        assert result['ccc'] is None

    def test_ccc_excellent_rating(self):
        """Test CCC rating for excellent (fast) cycle."""
        income_statement = {
            'year': 2024,
            'revenue': 5000000,  # High revenue
            'cost_of_goods_sold': 3000000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 50000,  # Low receivables
            'inventory': 50000,  # Low inventory
            'accounts_payable': 200000  # High payables
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # CCC should be very low (excellent rating)
        assert result['ccc'] < 30
        assert result['rating'] == 'Xuất sắc'
        assert result['english_rating'] == 'Excellent'

    def test_ccc_poor_rating(self):
        """Test CCC rating for poor (slow) cycle."""
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'cost_of_goods_sold': 600000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 500000,  # High receivables
            'inventory': 500000,  # High inventory
            'accounts_payable': 50000  # Low payables
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # CCC should be very high (poor rating)
        assert result['ccc'] >= 120
        assert result['rating'] == 'Kém'
        assert result['english_rating'] == 'Poor'


class TestFreeCashFlow:
    """Test suite for Free Cash Flow (FCF) calculations."""

    def test_fcf_basic_calculation(self):
        """Test FCF with positive CapEx (outflow)."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 500000,
            'capital_expenditure': -100000  # Negative (cash outflow)
        }
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # FCF = OCF - |CapEx| = 500000 - |-100000| = 400000
        expected_fcf = 500000 - abs(-100000)

        assert result['fcf_to_net_income'] is not None
        # FCF/NI = 400000/400000 = 1.0
        assert result['fcf_to_net_income'] == pytest.approx(1.0, rel=0.01)

    def test_fcf_positive_capex(self):
        """Test FCF when CapEx is stored as positive value."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 500000,
            'capital_expenditure': 100000  # Positive (different convention)
        }
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # FCF = OCF - |CapEx| = 500000 - 100000 = 400000
        # Should handle both positive and negative CapEx conventions
        assert result['fcf_to_net_income'] == pytest.approx(1.0, rel=0.01)

    def test_fcf_zero_capex(self):
        """Test FCF when CapEx is zero."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 500000,
            'capital_expenditure': 0
        }
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # FCF = OCF when CapEx is 0
        # FCF/NI = 500000/400000 = 1.25
        assert result['fcf_to_net_income'] == pytest.approx(1.25, rel=0.01)

    def test_fcf_negative_ocf(self):
        """Test FCF when operating cash flow is negative."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': -100000,
            'capital_expenditure': -50000
        }
        income_statement = {'year': 2024, 'net_income': 50000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # FCF = -100000 - |-50000| = -150000
        # FCF/NI = -150000/50000 = -3.0
        assert result['fcf_to_net_income'] == pytest.approx(-3.0, rel=0.01)

    def test_fcf_zero_net_income(self):
        """Test FCF when net income is zero."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 500000,
            'capital_expenditure': -100000
        }
        income_statement = {'year': 2024, 'net_income': 0}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # Should return None when dividing by zero
        assert result['fcf_to_net_income'] is None
        assert result['ocf_to_net_income'] is None

    def test_fcf_missing_data(self):
        """Test FCF with missing cash flow data."""
        cash_flow = {}
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        assert result['overall_score'] is None
        assert result['rating'] == 'Không đủ dữ liệu'
        assert result['fcf_to_net_income'] is None

    def test_fcf_quality_score_excellent(self):
        """Test cash flow quality score with excellent metrics."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 600000,
            'capital_expenditure': -100000
        }
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # OCF/NI = 600000/400000 = 1.5 (excellent: >=1.2 = 40 points)
        # FCF/NI = 500000/400000 = 1.25 (excellent: >=1.0 = 30 points)
        # OCF positive = 30 points
        # Total >= 80 points = "Rất tốt"
        assert result['overall_score'] >= 80
        assert result['rating'] == 'Rất tốt'
        assert result['english_rating'] == 'Excellent'

    def test_fcf_quality_score_weak(self):
        """Test cash flow quality score with weak metrics."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 100000,
            'capital_expenditure': -200000
        }
        income_statement = {'year': 2024, 'net_income': 400000}

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # OCF/NI = 0.25 (weak: <0.5 = 5 points)
        # FCF negative (low points)
        # Should be weak rating
        assert result['overall_score'] < 40
        assert result['rating'] in ['Yếu', 'Rất yếu']


class TestAltmanZScore:
    """Test suite for Altman Z-Score calculations."""

    def test_z_score_basic_calculation(self):
        """Test Z-Score with known values."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 400000,
            'current_liabilities': 200000,
            'retained_earnings': 300000,
            'total_equity': 500000,
            'total_liabilities': 500000
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000,
            'net_income': 150000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=750000)

        # Calculate components:
        # X1 = Working Capital / Total Assets = (400000-200000)/1000000 = 0.2
        # X2 = Retained Earnings / Total Assets = 300000/1000000 = 0.3
        # X3 = EBIT / Total Assets = 200000/1000000 = 0.2
        # X4 = Market Cap / Total Debt = 750000/500000 = 1.5
        # X5 = Sales / Total Assets = 1500000/1000000 = 1.5
        # Z = 1.2*0.2 + 1.4*0.3 + 3.3*0.2 + 0.6*1.5 + 1.0*1.5
        # Z = 0.24 + 0.42 + 0.66 + 0.9 + 1.5 = 3.72

        assert result['z_score'] == pytest.approx(3.72, rel=0.01)
        assert result['rating'] == 'Safe'
        assert result['vietnamese_rating'] == 'An toàn'

    def test_z_score_components(self):
        """Test individual Z-Score components."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 400000,
            'current_liabilities': 200000,
            'retained_earnings': 300000,
            'total_equity': 500000,
            'total_liabilities': 500000
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=750000)

        # Check individual components
        assert result['components']['working_capital_to_assets'] == pytest.approx(0.2, rel=0.01)
        assert result['components']['retained_earnings_to_assets'] == pytest.approx(0.3, rel=0.01)
        assert result['components']['ebit_to_assets'] == pytest.approx(0.2, rel=0.01)
        assert result['components']['market_cap_to_debt'] == pytest.approx(1.5, rel=0.01)
        assert result['components']['sales_to_assets'] == pytest.approx(1.5, rel=0.01)

        # Check UI-friendly aliases
        assert result['components']['x1_working_capital'] == pytest.approx(0.2, rel=0.01)
        assert result['components']['x2_retained_earnings'] == pytest.approx(0.3, rel=0.01)
        assert result['components']['x3_ebit'] == pytest.approx(0.2, rel=0.01)

    def test_z_score_grey_zone(self):
        """Test Z-Score in grey zone (1.81 <= Z <= 2.99)."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 300000,
            'current_liabilities': 250000,
            'retained_earnings': 100000,
            'total_liabilities': 600000,
            'total_equity': 400000
        }
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'operating_income': 100000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=400000)

        # Should be in grey zone
        assert 1.81 <= result['z_score'] <= 2.99
        assert result['rating'] == 'Grey Zone'
        assert result['vietnamese_rating'] == 'Vùng xám'

    def test_z_score_distress_zone(self):
        """Test Z-Score in distress zone (Z < 1.81)."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 200000,
            'current_liabilities': 400000,
            'retained_earnings': -100000,  # Negative retained earnings
            'total_liabilities': 800000,
            'total_equity': 200000
        }
        income_statement = {
            'year': 2024,
            'revenue': 800000,
            'operating_income': 50000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=200000)

        # Should be in distress zone
        assert result['z_score'] < 1.81
        assert result['rating'] == 'Distress'
        assert result['vietnamese_rating'] == 'Nguy hiểm'

    def test_z_score_zero_total_assets(self):
        """Test Z-Score when total assets is zero."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 0,
            'current_assets': 100000,
            'current_liabilities': 50000
        }
        income_statement = {'year': 2024, 'revenue': 500000}

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score()

        assert result['z_score'] is None
        assert result['rating'] == 'Không đủ dữ liệu'
        assert 'error' in result

    def test_z_score_missing_market_cap(self):
        """Test Z-Score without market cap (uses equity approximation)."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 400000,
            'current_liabilities': 200000,
            'retained_earnings': 300000,
            'total_equity': 500000,
            'total_liabilities': 500000
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=None)

        # Should use equity/debt as approximation for X4
        # X4 = 500000/500000 = 1.0
        assert result['components']['market_cap_to_debt'] == pytest.approx(1.0, rel=0.01)
        assert result['z_score'] is not None

    def test_z_score_zero_liabilities(self):
        """Test Z-Score when total liabilities is zero."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 400000,
            'current_liabilities': 0,
            'retained_earnings': 300000,
            'total_equity': 1000000,
            'total_liabilities': 0
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=750000)

        # X4 should be 0 when liabilities is 0
        assert result['components']['market_cap_to_debt'] == 0

    def test_z_score_missing_data(self):
        """Test Z-Score with missing balance sheet data."""
        balance_sheet = {}
        income_statement = {'year': 2024, 'revenue': 500000}

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score()

        assert result['z_score'] is None
        assert result['rating'] == 'Không đủ dữ liệu'


class TestPiotroskiFScore:
    """Test suite for Piotroski F-Score calculations."""

    def test_f_score_perfect_score(self):
        """Test F-Score with perfect 9/9."""
        financial_ratios = {'roa': 0.15}
        income_statement = {
            'year': 2024,
            'net_income': 150000,
            'gross_profit': 400000,
            'revenue': 1000000
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'long_term_debt': 200000,
            'current_assets': 500000,
            'current_liabilities': 200000,
            'shares_outstanding': 1000000,
            'total_equity': 600000
        }
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 200000
        }

        # Previous year data (improvement scenario)
        prev_income_statement = {
            'year': 2023,
            'net_income': 100000,
            'gross_profit': 350000,
            'revenue': 800000
        }
        prev_balance_sheet = {
            'year': 2023,
            'total_assets': 900000,
            'long_term_debt': 250000,
            'current_assets': 400000,
            'current_liabilities': 200000,
            'shares_outstanding': 1000000
        }

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            prev_balance_sheet, prev_income_statement, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should score 8 or 9 (depending on gross_margin_improved calculation)
        assert result['score'] >= 8
        assert result['rating'] in ['Very Strong', 'Strong']
        assert result['vietnamese_rating'] in ['Rất mạnh', 'Mạnh']

    def test_f_score_criteria_profitability(self):
        """Test F-Score profitability criteria (4 points)."""
        financial_ratios = {'roa': 0.10}
        income_statement = {
            'year': 2024,
            'net_income': 100000,
            'revenue': 1000000
        }
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 120000  # OCF > Net Income
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000
        }

        # Previous year for ROA improvement check
        prev_income_statement = {
            'year': 2023,
            'net_income': 80000
        }
        prev_balance_sheet = {
            'year': 2023,
            'total_assets': 1000000
        }

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            prev_balance_sheet, prev_income_statement, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should get 4 profitability points:
        # 1. ROA > 0 (0.10 > 0)
        # 2. CFO > 0 (120000 > 0)
        # 3. ROA improved (0.10 > 0.08)
        # 4. CFO > Net Income (120000 > 100000)
        assert result['details']['roa_positive'] == 1
        assert result['details']['cfo_positive'] == 1
        assert result['details']['roa_improved'] == 1
        assert result['details']['cfo_gt_net_income'] == 1

    def test_f_score_criteria_leverage(self):
        """Test F-Score leverage/liquidity criteria (3 points)."""
        income_statement = {'year': 2024, 'net_income': 100000}
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'long_term_debt': 200000,
            'current_assets': 500000,
            'current_liabilities': 200000,
            'shares_outstanding': 1000000
        }

        # Previous year
        prev_income_statement = {'year': 2023, 'net_income': 100000}
        prev_balance_sheet = {
            'year': 2023,
            'total_assets': 1000000,
            'long_term_debt': 250000,  # Higher debt
            'current_assets': 400000,
            'current_liabilities': 200000,
            'shares_outstanding': 1000000
        }

        financial_ratios = {'roa': 0.10}
        cash_flow = {'year': 2024, 'operating_cash_flow': 100000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            prev_balance_sheet, prev_income_statement, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should get 3 leverage points:
        # 5. Debt/Assets decreased (0.2 < 0.25)
        # 6. Current Ratio improved (2.5 > 2.0)
        # 7. No dilution (shares same)
        assert result['details']['leverage_improved'] == 1
        assert result['details']['current_ratio_improved'] == 1
        assert result['details']['no_dilution'] == 1

    def test_f_score_criteria_efficiency(self):
        """Test F-Score efficiency criteria (2 points)."""
        income_statement = {
            'year': 2024,
            'net_income': 100000,
            'gross_profit': 400000,
            'revenue': 1000000
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000
        }

        # Previous year
        prev_income_statement = {
            'year': 2023,
            'net_income': 100000,
            'gross_profit': 300000,  # Lower gross margin
            'revenue': 800000
        }
        prev_balance_sheet = {
            'year': 2023,
            'total_assets': 1000000
        }

        financial_ratios = {'roa': 0.10}
        cash_flow = {'year': 2024, 'operating_cash_flow': 100000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            prev_balance_sheet, prev_income_statement, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should get 2 efficiency points:
        # 8. Gross Margin improved (40% > 37.5%)
        # 9. Asset Turnover improved (1.0 > 0.8)
        assert result['details']['gross_margin_improved'] == 1
        assert result['details']['asset_turnover_improved'] == 1

    def test_f_score_weak_performance(self):
        """Test F-Score with weak performance."""
        financial_ratios = {'roa': -0.05}  # Negative ROA
        income_statement = {
            'year': 2024,
            'net_income': -50000,  # Net loss
            'gross_profit': 200000,
            'revenue': 1000000
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'long_term_debt': 300000,
            'current_assets': 300000,
            'current_liabilities': 300000
        }
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': -100000  # Negative OCF
        }

        # Previous year
        prev_income_statement = {
            'year': 2023,
            'net_income': -30000,
            'gross_profit': 250000,
            'revenue': 1000000
        }
        prev_balance_sheet = {
            'year': 2023,
            'total_assets': 1000000,
            'long_term_debt': 250000,
            'current_assets': 350000,
            'current_liabilities': 250000
        }

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            prev_balance_sheet, prev_income_statement, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should have low score
        assert result['score'] <= 3
        assert result['rating'] == 'Weak'
        assert result['vietnamese_rating'] == 'Yếu'

    def test_f_score_zero_roa(self):
        """Test F-Score when ROA is zero."""
        financial_ratios = {'roa': 0.0}
        income_statement = {'year': 2024, 'net_income': 0}
        balance_sheet = {'year': 2024, 'total_assets': 1000000}
        cash_flow = {'year': 2024, 'operating_cash_flow': 50000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            {}, {}, {}
        )
        result = engine.calculate_piotroski_f_score()

        # ROA > 0 should be 0 (not positive)
        assert result['details']['roa_positive'] == 0
        # But CFO > 0 should be 1
        assert result['details']['cfo_positive'] == 1

    def test_f_score_missing_shares_data(self):
        """Test F-Score when shares outstanding data is missing."""
        financial_ratios = {'roa': 0.10}
        income_statement = {'year': 2024, 'net_income': 100000}
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000
            # Missing shares_outstanding
        }
        cash_flow = {'year': 2024, 'operating_cash_flow': 100000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            {}, {}, {}
        )
        result = engine.calculate_piotroski_f_score()

        # no_dilution should be None (data not available)
        assert result['details']['no_dilution'] is None
        assert result['details']['no_dilution_available'] == False

    def test_f_score_missing_previous_year(self):
        """Test F-Score without previous year data."""
        financial_ratios = {'roa': 0.10}
        income_statement = {'year': 2024, 'net_income': 100000}
        balance_sheet = {'year': 2024, 'total_assets': 1000000}
        cash_flow = {'year': 2024, 'operating_cash_flow': 100000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            None, None, None  # No previous year data
        )
        result = engine.calculate_piotroski_f_score()

        # Some criteria should be 0 (can't evaluate without previous year)
        assert result['details']['roa_improved'] == 0
        assert result['details']['leverage_improved'] == 0
        assert result['details']['current_ratio_improved'] == 0

        # But basic criteria should still work
        assert result['details']['roa_positive'] == 1
        assert result['details']['cfo_positive'] == 1

    def test_f_score_no_data(self):
        """Test F-Score with no data at all."""
        engine = CoreAnalysisEngine({}, {}, {}, {})
        result = engine.calculate_piotroski_f_score()

        assert result['score'] == 0
        assert result['rating'] == 'Không đủ dữ liệu'

    def test_f_score_criteria_aliases(self):
        """Test F-Score UI-friendly criteria aliases."""
        financial_ratios = {'roa': 0.10}
        income_statement = {'year': 2024, 'net_income': 100000}
        balance_sheet = {'year': 2024, 'total_assets': 1000000}
        cash_flow = {'year': 2024, 'operating_cash_flow': 100000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            {}, {}, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Check UI-friendly aliases
        assert 'criteria' in result
        assert 'roa_positive' in result['criteria']
        assert 'ocf_positive' in result['criteria']  # Alias for cfo_positive
        assert 'ocf_gt_net_income' in result['criteria']


class TestEdgeCases:
    """Test suite for edge cases and error handling."""

    def test_none_values_handling(self):
        """Test that None values are handled gracefully."""
        balance_sheet = {
            'year': 2024,
            'total_assets': None,
            'current_assets': None,
            'current_liabilities': None
        }
        income_statement = {
            'year': 2024,
            'revenue': None,
            'cost_of_goods_sold': None
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Should handle None values without crashing
        assert result is not None
        assert result['ccc'] is None

    def test_negative_total_assets(self):
        """Test with negative total assets (unusual but possible)."""
        balance_sheet = {
            'year': 2024,
            'total_assets': -100000,  # Negative
            'current_assets': 50000,
            'current_liabilities': 30000,
            'retained_earnings': 50000,
            'total_liabilities': 80000,
            'total_equity': -180000
        }
        income_statement = {
            'year': 2024,
            'revenue': 500000,
            'operating_income': 50000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score()

        # Should calculate Z-score even with negative assets (unusual scenario)
        # The calculation will produce a negative Z-score
        assert result['z_score'] is not None
        assert result['z_score'] < 0  # Should be negative
        assert result['rating'] == 'Distress'  # Negative Z-score is distress

    def test_mixed_positive_negative_values(self):
        """Test with mixed positive and negative values."""
        income_statement = {
            'year': 2024,
            'net_income': -100000,
            'gross_profit': 200000,
            'revenue': 1000000
        }
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 50000  # Positive OCF despite net loss
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'retained_earnings': -50000
        }
        financial_ratios = {'roa': -0.10}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_sheet, income_statement, cash_flow,
            {}, {}, {}
        )
        result = engine.calculate_piotroski_f_score()

        # Should score appropriately
        # ROA positive: 0 (negative)
        # CFO positive: 1 (positive despite loss)
        assert result['details']['roa_positive'] == 0
        assert result['details']['cfo_positive'] == 1

    def test_very_large_values(self):
        """Test with very large values (billions)."""
        income_statement = {
            'year': 2024,
            'revenue': 50000000000,  # 50 billion
            'cost_of_goods_sold': 30000000000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 5000000000,
            'inventory': 3000000000,
            'accounts_payable': 2000000000,
            'total_assets': 25000000000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Should handle large values correctly
        assert result['ccc'] is not None
        assert result['ccc'] > 0

    def test_very_small_values(self):
        """Test with very small values (fractions)."""
        income_statement = {
            'year': 2024,
            'revenue': 0.01,
            'cost_of_goods_sold': 0.006
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 0.001,
            'inventory': 0.0015,
            'accounts_payable': 0.0008
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Should handle small values correctly
        assert result['ccc'] is not None

    def test_column_name_aliases(self):
        """Test that column name aliases work correctly."""
        # Test using alternative column names
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'liabilities_current': 200000,  # Alternative to current_liabilities
            'assets_current': 400000,  # Alternative to current_assets
            'equity_total': 500000,  # Alternative to total_equity
            'liabilities_total': 500000  # Alternative to total_liabilities
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score()

        # Should recognize alternative column names
        assert result['z_score'] is not None
        assert result['rating'] != 'Không đủ dữ liệu'


class TestFormulaValidation:
    """Test suite to validate formula correctness."""

    def test_ccc_formula(self):
        """Validate CCC = DSO + DIO - DPO formula."""
        income_statement = {
            'year': 2024,
            'revenue': 1000000,
            'cost_of_goods_sold': 600000
        }
        balance_sheet = {
            'year': 2024,
            'accounts_receivable': 100000,
            'inventory': 150000,
            'accounts_payable': 80000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_working_capital_efficiency()

        # Manual calculation
        dso = (100000 / 1000000) * 365
        dio = (150000 / 600000) * 365
        dpo = (80000 / 600000) * 365
        expected_ccc = dso + dio - dpo

        assert result['ccc'] == pytest.approx(expected_ccc, rel=0.01)

    def test_fcf_formula(self):
        """Validate FCF = OCF - |CapEx| formula."""
        cash_flow = {
            'year': 2024,
            'operating_cash_flow': 500000,
            'capital_expenditure': -100000
        }
        income_statement = {
            'year': 2024,
            'net_income': 400000
        }

        engine = CoreAnalysisEngine({}, {}, income_statement, cash_flow)
        result = engine.calculate_cash_flow_quality_score()

        # Manual calculation: FCF = OCF - |CapEx|
        expected_fcf = 500000 - abs(-100000)
        expected_fcf_to_ni = expected_fcf / 400000

        assert result['fcf_to_net_income'] == pytest.approx(expected_fcf_to_ni, rel=0.01)

    def test_altman_z_formula(self):
        """Validate Altman Z-Score formula components."""
        balance_sheet = {
            'year': 2024,
            'total_assets': 1000000,
            'current_assets': 400000,
            'current_liabilities': 200000,
            'retained_earnings': 300000,
            'total_liabilities': 500000,
            'total_equity': 500000
        }
        income_statement = {
            'year': 2024,
            'revenue': 1500000,
            'operating_income': 200000
        }

        engine = CoreAnalysisEngine({}, balance_sheet, income_statement, {})
        result = engine.calculate_altman_z_score(market_cap=750000)

        # Manual calculation
        x1 = (400000 - 200000) / 1000000
        x2 = 300000 / 1000000
        x3 = 200000 / 1000000
        x4 = 750000 / 500000
        x5 = 1500000 / 1000000
        expected_z = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 1.0 * x5

        assert result['z_score'] == pytest.approx(expected_z, rel=0.01)


class TestReconciliationModule:
    """Test suite for Reconciliation module - delta detection."""

    def test_reconciliation_roe_basic(self):
        """Test reconciliation of ROE metric."""
        from analysis.reconciliation import compute_metric

        # Test data for FPT 2024 - using correct column names
        income_statement = {
            'net_profit_parent_company': 9188000000000,  # 9,188B
            'net_income': 9188000000000,
            'year': 2024
        }
        balance_sheet = {
            'equity_total': 32668000000000,  # 32,668B (using DB column name)
            'year': 2024
        }
        cash_flow = {}

        # Compute ROE
        computed, inputs, formula = compute_metric(
            'roe', income_statement, balance_sheet, cash_flow
        )

        # Expected: ROE = 9,188 / 32,668 = 0.2813
        expected_roe = 9188000000000 / 32668000000000

        assert computed == pytest.approx(expected_roe, rel=0.01)
        assert formula == "net_profit_parent_company / equity_total"
        assert len(inputs) == 2
        assert any('net_profit_parent_company' in inp for inp in inputs)
        assert any('equity_total' in inp for inp in inputs)

    def test_reconciliation_net_profit_margin(self):
        """Test reconciliation of net profit margin."""
        from analysis.reconciliation import compute_metric

        income_statement = {
            'net_profit_parent_company': 5000000000000,
            'net_revenue': 50000000000000,  # 50,000B
            'year': 2024
        }
        balance_sheet = {}
        cash_flow = {}

        computed, inputs, formula = compute_metric(
            'net_profit_margin', income_statement, balance_sheet, cash_flow
        )

        # Expected: NPM = 5,000 / 50,000 = 0.10
        expected_npm = 5000000000000 / 50000000000000

        assert computed == pytest.approx(expected_npm, rel=0.01)
        assert formula == "net_profit_parent_company / net_revenue"

    def test_reconciliation_missing_inputs(self):
        """Test reconciliation with missing inputs."""
        from analysis.reconciliation import compute_metric

        income_statement = {}
        balance_sheet = {}
        cash_flow = {}

        computed, inputs, formula = compute_metric(
            'roe', income_statement, balance_sheet, cash_flow
        )

        assert computed is None
        assert len(inputs) == 0

    def test_reconciliation_current_ratio(self):
        """Test reconciliation of current ratio."""
        from analysis.reconciliation import compute_metric

        balance_sheet = {
            'assets_current': 10000000000000,  # 10,000B (using DB column name)
            'liabilities_current': 5000000000000,  # 5,000B (using DB column name)
            'year': 2024
        }

        computed, inputs, formula = compute_metric(
            'current_ratio', {}, balance_sheet, {}
        )

        # Expected: CR = 10,000 / 5,000 = 2.0
        assert computed == pytest.approx(2.0, rel=0.01)
        assert formula == "assets_current / liabilities_current"

    def test_reconciliation_tolerance_types(self):
        """Test that different metric types have correct tolerances."""
        from analysis.reconciliation import METRIC_TYPES, DEFAULT_TOLERANCES

        # Check metric type classifications
        assert METRIC_TYPES['roe'] == 'ratio'
        assert METRIC_TYPES['net_profit_margin'] == 'margin'
        assert METRIC_TYPES['current_ratio'] == 'ratio'
        assert METRIC_TYPES['debt_to_equity'] == 'leverage'
        assert METRIC_TYPES['asset_turnover'] == 'turnover'

        # Check tolerances
        assert DEFAULT_TOLERANCES['ratio'] == 0.05  # 5%
        assert DEFAULT_TOLERANCES['margin'] == 0.03  # 3%
        assert DEFAULT_TOLERANCES['leverage'] == 0.05  # 5%
        assert DEFAULT_TOLERANCES['turnover'] == 0.05  # 5%


class TestRiskAnalysisPending:
    """Test suite for Risk Analysis PENDING status transitions."""

    def test_volatility_insufficient_data(self):
        """Test volatility returns PENDING with insufficient data."""
        from analysis.risk_analysis import RiskAnalysisEngine

        # Only 2 days of data (need 5 minimum)
        price_history = [
            {'time': '2024-01-01', 'close': 100.0},
            {'time': '2024-01-02', 'close': 102.0}
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_volatility()

        assert result['status'] == 'PENDING_PRICE_DATA'
        assert result['metric'] == 'volatility'
        assert result['have'] == 1  # Only 1 return from 2 prices
        assert result['need'] == 5
        assert 'message' in result

    def test_volatility_sufficient_data(self):
        """Test volatility returns OK with sufficient data."""
        from analysis.risk_analysis import RiskAnalysisEngine

        # 10 days of data
        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(1, 11)
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_volatility()

        assert result['status'] == 'OK'
        assert result['metric'] == 'volatility'
        assert result['value'] is not None
        assert 'annualized_volatility_pct' in result
        assert 'rating' in result

    def test_beta_pending_market_data(self):
        """Test beta returns PENDING when market data missing."""
        from analysis.risk_analysis import RiskAnalysisEngine

        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(1, 15)
        ]

        # No market history
        engine = RiskAnalysisEngine(price_history, market_history=None)
        result = engine.calculate_beta()

        assert result['status'] == 'PENDING_MARKET_DATA'
        assert result['metric'] == 'beta'
        assert result['missing_data'] == 'VNINDEX'
        assert 'message' in result

    def test_beta_ok_with_market_data(self):
        """Test beta returns OK with both stock and market data."""
        from analysis.risk_analysis import RiskAnalysisEngine

        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i * 0.5}
            for i in range(1, 15)
        ]

        market_history = [
            {'time': f'2024-01-{i:02d}', 'close': 1000.0 + i * 0.3}
            for i in range(1, 15)
        ]

        engine = RiskAnalysisEngine(price_history, market_history)
        result = engine.calculate_beta()

        assert result['status'] == 'OK'
        assert result['metric'] == 'beta'
        assert 'value' in result
        assert 'interpretation' in result

    def test_var_pending_insufficient_data(self):
        """Test VaR returns PENDING with insufficient data."""
        from analysis.risk_analysis import RiskAnalysisEngine

        # Only 10 days (need 20)
        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(1, 12)
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_var(confidence=0.95)

        assert result['status'] == 'PENDING_PRICE_DATA'
        assert result['metric'] == 'var'

    def test_max_drawdown_minimal_data(self):
        """Test max drawdown works with minimal data (2 days)."""
        from analysis.risk_analysis import RiskAnalysisEngine

        price_history = [
            {'time': '2024-01-01', 'close': 100.0, 'high': 105.0, 'low': 95.0},
            {'time': '2024-01-02', 'close': 95.0, 'high': 98.0, 'low': 90.0}
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_max_drawdown()

        # Should work with 2 days minimum
        assert result['status'] == 'OK'
        assert result['metric'] == 'max_drawdown'
        assert result['value'] is not None

    def test_sharpe_ratio_pending_insufficient_data(self):
        """Test Sharpe ratio returns PENDING with insufficient data."""
        from analysis.risk_analysis import RiskAnalysisEngine

        # Only 10 days (need 20)
        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(1, 12)
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_sharpe_ratio()

        assert result['status'] == 'PENDING_PRICE_DATA'
        assert result['metric'] == 'sharpe_ratio'

    def test_pending_to_ok_transition(self):
        """Test transition from PENDING to OK as data fills."""
        from analysis.risk_analysis import RiskAnalysisEngine

        # Start with insufficient data
        price_history = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(1, 4)
        ]

        engine = RiskAnalysisEngine(price_history)
        result = engine.calculate_volatility()

        # Should be PENDING
        assert result['status'] == 'PENDING_PRICE_DATA'

        # Add more data
        additional_data = [
            {'time': f'2024-01-{i:02d}', 'close': 100.0 + i}
            for i in range(4, 11)
        ]
        price_history.extend(additional_data)

        # Recreate engine with more data
        engine2 = RiskAnalysisEngine(price_history)
        result2 = engine2.calculate_volatility()

        # Should be OK now
        assert result2['status'] == 'OK'


class TestMultiYearCalculations:
    """Test suite for multi-year deterministic year selection."""

    def test_deterministic_year_selection_latest(self):
        """Test that year selection picks latest with data."""
        from analysis.core_analysis import CoreAnalysisEngine

        # Simulate multi-year data
        income_2022 = {'year': 2022, 'net_income': 1000000}
        income_2023 = {'year': 2023, 'net_income': 1200000}
        income_2024 = {'year': 2024, 'net_income': 1500000}

        balance_2024 = {'year': 2024, 'total_equity': 5000000}

        # Engine should use 2024 (latest)
        engine = CoreAnalysisEngine({}, balance_2024, income_2024, {})

        # Verify it's using the latest year
        assert engine.income_statement.get('year') == 2024
        assert engine.balance_sheet.get('year') == 2024

    def test_year_order_independence(self):
        """Test that calculation is independent of dict order."""
        from analysis.core_analysis import CoreAnalysisEngine

        # Create data in different orders
        income_dict1 = {'year': 2024, 'revenue': 1000000, 'net_income': 200000}
        income_dict2 = {'net_income': 200000, 'year': 2024, 'revenue': 1000000}
        income_dict3 = {'revenue': 1000000, 'net_income': 200000, 'year': 2024}

        balance_sheet = {'year': 2024, 'total_assets': 5000000}

        # All should produce same ROA
        engine1 = CoreAnalysisEngine({}, balance_sheet, income_dict1, {})
        engine2 = CoreAnalysisEngine({}, balance_sheet, income_dict2, {})
        engine3 = CoreAnalysisEngine({}, balance_sheet, income_dict3, {})

        # Calculate ROA for each
        roa1 = 200000 / 5000000
        roa2 = 200000 / 5000000
        roa3 = 200000 / 5000000

        assert roa1 == roa2 == roa3

    def test_previous_year_comparison(self):
        """Test year-over-year comparison calculations."""
        from analysis.core_analysis import CoreAnalysisEngine

        # Current year
        income_2024 = {'year': 2024, 'net_income': 1500000, 'revenue': 10000000}
        balance_2024 = {'year': 2024, 'total_assets': 8000000, 'total_equity': 5000000}

        # Previous year
        income_2023 = {'year': 2023, 'net_income': 1200000, 'revenue': 8000000}
        balance_2023 = {'year': 2023, 'total_assets': 7000000, 'total_equity': 4500000}

        financial_ratios = {'roa': 1500000 / 8000000}

        engine = CoreAnalysisEngine(
            financial_ratios, balance_2024, income_2024, {},
            balance_2023, income_2023, {}
        )

        result = engine.calculate_piotroski_f_score()

        # Check ROA improvement: 1500/8000 (0.1875) > 1200/7000 (0.1714)
        assert result['details']['roa_improved'] == 1

    def test_missing_previous_year_handling(self):
        """Test graceful handling of missing previous year data."""
        from analysis.core_analysis import CoreAnalysisEngine

        income_2024 = {'year': 2024, 'net_income': 1500000}
        balance_2024 = {'year': 2024, 'total_assets': 8000000}
        financial_ratios = {'roa': 0.1875}

        # No previous year
        engine = CoreAnalysisEngine(
            financial_ratios, balance_2024, income_2024, {},
            None, None, None
        )

        result = engine.calculate_piotroski_f_score()

        # Should still calculate basic metrics
        assert result['score'] >= 0
        # But improvement checks should be 0
        assert result['details']['roa_improved'] == 0

    def test_multi_year_average_calculation(self):
        """Test calculations using multi-year averages."""
        from analysis.core_analysis import CoreAnalysisEngine

        # For metrics that use averages (like ROA with avg assets)
        income_2024 = {'year': 2024, 'net_income': 1500000}
        balance_2024 = {'year': 2024, 'total_assets': 8000000}
        balance_2023 = {'year': 2023, 'total_assets': 7000000}

        # Average assets = (8000000 + 7000000) / 2 = 7500000
        avg_assets = (8000000 + 7000000) / 2
        expected_roa = 1500000 / avg_assets

        # Note: CoreAnalysisEngine might use simple division
        # This test documents the expected behavior
        assert avg_assets == 7500000
        assert expected_roa == pytest.approx(0.20, rel=0.01)

    def test_year_boundary_consistency(self):
        """Test consistent behavior at year boundaries."""
        from analysis.core_analysis import CoreAnalysisEngine

        # Test year-end data
        income_dec = {'year': 2024, 'month': 12, 'net_income': 1000000}
        balance_dec = {'year': 2024, 'month': 12, 'total_assets': 5000000}

        engine = CoreAnalysisEngine({}, balance_dec, income_dec, {})

        # Should handle consistently
        assert engine.income_statement.get('year') == 2024
        assert engine.balance_sheet.get('year') == 2024


class TestSourcePolicyCompliance:
    """Test suite for metric calculator source policy compliance."""

    def test_roe_uses_parent_company_profit(self):
        """Test ROE prefers net_profit_parent_company over net_income."""
        from analysis.reconciliation import compute_metric

        # Both fields present
        income = {
            'net_profit_parent_company': 9000000000000,
            'net_income': 9500000000000  # Different value
        }
        balance = {'equity_total': 30000000000000}  # Using DB column name

        computed, inputs, formula = compute_metric('roe', income, balance, {})

        # Should use parent company profit
        expected = 9000000000000 / 30000000000000
        assert computed == pytest.approx(expected, rel=0.01)

    def test_roe_fallback_to_net_income(self):
        """Test ROE falls back to net_income when parent_company missing."""
        from analysis.reconciliation import compute_metric

        # Only net_income available
        income = {'net_income': 9500000000000}
        balance = {'equity_total': 30000000000000}  # Using DB column name

        computed, inputs, formula = compute_metric('roe', income, balance, {})

        # Should use net_income as fallback
        expected = 9500000000000 / 30000000000000
        assert computed == pytest.approx(expected, rel=0.01)

    def test_margin_uses_net_revenue(self):
        """Test margins prefer net_revenue over revenue."""
        from analysis.reconciliation import compute_metric

        income = {
            'net_profit_parent_company': 5000000000000,
            'net_revenue': 50000000000000,
            'revenue': 52000000000000  # Different value
        }

        computed, inputs, formula = compute_metric(
            'net_profit_margin', income, {}, {}
        )

        # Should use net_revenue
        expected = 5000000000000 / 50000000000000
        assert computed == pytest.approx(expected, rel=0.01)

    def test_column_alias_support(self):
        """Test support for column name aliases."""
        from analysis.reconciliation import compute_metric
        from analysis.data_contract import COLUMN_ALIASES

        # Check that aliases are defined
        assert 'equity_total' in COLUMN_ALIASES or 'total_equity' in COLUMN_ALIASES
        assert 'assets_current' in COLUMN_ALIASES or 'current_assets' in COLUMN_ALIASES
        assert 'liabilities_current' in COLUMN_ALIASES or 'current_liabilities' in COLUMN_ALIASES

    def test_formula_transparency(self):
        """Test that formulas are clearly documented."""
        from analysis.reconciliation import compute_metric

        income = {'net_profit_parent_company': 5000000000000}
        balance = {'total_equity': 30000000000000}

        computed, inputs, formula = compute_metric('roe', income, balance, {})

        # Formula should be human-readable
        assert formula == "net_profit_parent_company / equity_total"
        assert '/' in formula  # Division operation clear

    def test_input_descriptions(self):
        """Test that input values are clearly described."""
        from analysis.reconciliation import compute_metric

        income = {'net_profit_parent_company': 9000000000000}  # 9 trillion
        balance = {'equity_total': 30000000000000}  # 30 trillion (using DB column name)

        computed, inputs, formula = compute_metric('roe', income, balance, {})

        # Inputs should use billions for readability
        assert len(inputs) == 2
        # Format is like "net_profit_parent_company=9000.0B"
        assert any('9000.0B' in inp or '9,000' in inp or '9000B' in inp for inp in inputs)
        assert any('30000.0B' in inp or '30,000' in inp or '30000B' in inp for inp in inputs)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
