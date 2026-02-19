"""
Golden Output Tests - Vietnamese Financial Analysis Webapp

Tests that verify key metrics remain stable across runs for specific stocks.
These tests act as regression tests to catch unintended changes in calculations.

Golden Stocks: FPT, VCB, HPG, MWG, GAS
- Well-known, liquid Vietnamese stocks
- Diverse sectors (Technology, Banking, Steel, Retail, Gas)
- Stable financial reporting

Author: QA Team
Version: 1.0.0
Date: 2026-02-16
"""

import pytest
import sys
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from analysis.core_analysis import CoreAnalysisEngine
from analysis.reconciliation import compute_metric


class TestGoldenOutputsFPT:
    """Golden output tests for FPT (Technology)."""

    def test_fpt_2024_roe_approximate(self):
        """Test FPT 2024 ROE is in expected range."""
        # FPT typical ROE: 25-30%
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 9188000000000,  # ~9,188B VND
            'net_income': 9188000000000
        }
        balance_sheet = {
            'year': 2024,
            'total_equity': 32668000000000,  # ~32,668B VND
            'total_assets': 50000000000000
        }

        computed, inputs, formula = compute_metric(
            'roe', income_statement, balance_sheet, {}
        )

        # FPT ROE should be ~28%
        expected_roe = 9188000000000 / 32668000000000

        assert computed == pytest.approx(expected_roe, rel=0.001)
        assert 0.25 <= computed <= 0.35  # Sanity check: 25-35%
        assert formula == "net_profit_parent_company / equity_total"

    def test_fpt_2024_roa_approximate(self):
        """Test FPT 2024 ROA is in expected range."""
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 9188000000000
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 50000000000000  # ~50,000B VND
        }

        computed, inputs, formula = compute_metric(
            'roa', income_statement, balance_sheet, {}
        )

        # FPT ROA should be ~18%
        expected_roa = 9188000000000 / 50000000000000

        assert computed == pytest.approx(expected_roa, rel=0.001)
        assert 0.15 <= computed <= 0.25  # Sanity check: 15-25%

    def test_fpt_net_margin_approximate(self):
        """Test FPT net profit margin is in expected range."""
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 9188000000000,
            'net_revenue': 36000000000000  # ~36,000B VND
        }

        computed, inputs, formula = compute_metric(
            'net_profit_margin', income_statement, {}, {}
        )

        # FPT net margin should be ~25%
        expected_margin = 9188000000000 / 36000000000000

        assert computed == pytest.approx(expected_margin, rel=0.001)
        assert 0.20 <= computed <= 0.30  # Sanity check: 20-30%

    def test_fpt_dict_order_independence(self):
        """Test FPT calculations are independent of dict order."""
        base_data = {
            'net_profit_parent_company': 9188000000000,
            'total_equity': 32668000000000
        }

        # Create dicts in different orders
        income1 = {'year': 2024, 'net_profit_parent_company': 9188000000000}
        income2 = {'net_profit_parent_company': 9188000000000, 'year': 2024}
        income3 = {'year': 2024, 'net_profit_parent_company': 9188000000000, 'revenue': 36000000000000}

        balance1 = {'year': 2024, 'total_equity': 32668000000000}
        balance2 = {'total_equity': 32668000000000, 'year': 2024}

        computed1, _, _ = compute_metric('roe', income1, balance1, {})
        computed2, _, _ = compute_metric('roe', income2, balance2, {})
        computed3, _, _ = compute_metric('roe', income3, balance1, {})

        # All should produce same ROE
        assert computed1 == computed2 == computed3


class TestGoldenOutputsVCB:
    """Golden output tests for VCB (Banking)."""

    def test_vcb_2024_roe_approximate(self):
        """Test VCB 2024 ROE is in expected range."""
        # VCB typical ROE: 20-25% (banking sector)
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 28000000000000  # ~28,000B VND
        }
        balance_sheet = {
            'year': 2024,
            'total_equity': 130000000000000  # ~130,000B VND
        }

        computed, inputs, formula = compute_metric(
            'roe', income_statement, balance_sheet, {}
        )

        expected_roe = 28000000000000 / 130000000000000

        assert computed == pytest.approx(expected_roe, rel=0.001)
        assert 0.18 <= computed <= 0.28  # Banking sector: 18-28%

    def test_vcb_roa_approximate(self):
        """Test VCB ROA is in expected range."""
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 28000000000000
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 1500000000000000  # ~1,500,000B VND (banks have large assets)
        }

        computed, inputs, formula = compute_metric(
            'roa', income_statement, balance_sheet, {}
        )

        expected_roa = 28000000000000 / 1500000000000000

        assert computed == pytest.approx(expected_roa, rel=0.001)
        assert 0.015 <= computed <= 0.025  # Banking ROA typically 1.5-2.5%


class TestGoldenOutputsHPG:
    """Golden output tests for HPG (Steel)."""

    def test_hpg_2024_profitability(self):
        """Test HPG 2024 profitability metrics."""
        # HPG (Hoa Phat Group) - cyclical steel industry
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 8000000000000,  # ~8,000B VND
            'net_revenue': 80000000000000,  # ~80,000B VND
            'gross_profit': 15000000000000  # ~15,000B VND
        }
        balance_sheet = {
            'year': 2024,
            'total_equity': 60000000000000,  # ~60,000B VND
            'total_assets': 120000000000000  # ~120,000B VND
        }

        # Test ROE
        roe, _, _ = compute_metric('roe', income_statement, balance_sheet, {})
        expected_roe = 8000000000000 / 60000000000000
        assert roe == pytest.approx(expected_roe, rel=0.001)

        # Test net margin
        npm, _, _ = compute_metric('net_profit_margin', income_statement, {}, {})
        expected_npm = 8000000000000 / 80000000000000
        assert npm == pytest.approx(expected_npm, rel=0.001)

        # Test gross margin
        gm, _, _ = compute_metric('gross_margin', income_statement, {}, {})
        expected_gm = 15000000000000 / 80000000000000
        assert gm == pytest.approx(expected_gm, rel=0.001)

        # Steel industry has lower margins
        assert 0.08 <= npm <= 0.15  # 8-15% net margin
        assert 0.15 <= gm <= 0.25  # 15-25% gross margin


class TestGoldenOutputsMWG:
    """Golden output tests for MWG (Retail)."""

    def test_mwg_2024_efficiency_ratios(self):
        """Test MWG 2024 efficiency ratios."""
        # MWG (Mobile World Investment) - retail, high turnover
        income_statement = {
            'year': 2024,
            'net_revenue': 120000000000000,  # ~120,000B VND (high revenue)
            'cost_of_goods_sold': 95000000000000  # ~95,000B VND
        }
        balance_sheet = {
            'year': 2024,
            'total_assets': 40000000000000,  # ~40,000B VND
            'inventory': 8000000000000,  # ~8,000B VND
            'current_assets': 25000000000000,
            'current_liabilities': 15000000000000
        }

        # Test asset turnover (should be high for retail)
        turnover, _, _ = compute_metric('asset_turnover', income_statement, balance_sheet, {})
        expected_turnover = 120000000000000 / 40000000000000
        assert turnover == pytest.approx(expected_turnover, rel=0.001)
        assert turnover >= 2.0  # Retail typically has high turnover

        # Test current ratio
        cr, _, _ = compute_metric('current_ratio', {}, balance_sheet, {})
        expected_cr = 25000000000000 / 15000000000000
        assert cr == pytest.approx(expected_cr, rel=0.001)
        assert 1.2 <= cr <= 2.5  # Healthy current ratio

        # Test inventory turnover
        inv_turnover, _, _ = compute_metric('inventory_turnover', income_statement, balance_sheet, {})
        expected_inv_turnover = 95000000000000 / 8000000000000
        assert inv_turnover == pytest.approx(expected_inv_turnover, rel=0.001)


class TestGoldenOutputsGAS:
    """Golden output tests for GAS (Gas/Energy)."""

    def test_gas_2024_profitability(self):
        """Test GAS 2024 profitability metrics."""
        # GAS (PV Gas) - energy sector, stable cash flows
        income_statement = {
            'year': 2024,
            'net_profit_parent_company': 9000000000000,  # ~9,000B VND
            'net_revenue': 70000000000000,  # ~70,000B VND
            'operating_profit': 14000000000000  # ~14,000B VND
        }
        balance_sheet = {
            'year': 2024,
            'total_equity': 50000000000000,  # ~50,000B VND
            'total_assets': 90000000000000  # ~90,000B VND
        }

        # Test ROE
        roe, _, _ = compute_metric('roe', income_statement, balance_sheet, {})
        expected_roe = 9000000000000 / 50000000000000
        assert roe == pytest.approx(expected_roe, rel=0.001)
        assert 0.15 <= roe <= 0.25  # Energy sector typical ROE

        # Test net margin
        npm, _, _ = compute_metric('net_profit_margin', income_statement, {}, {})
        expected_npm = 9000000000000 / 70000000000000
        assert npm == pytest.approx(expected_npm, rel=0.001)
        assert 0.10 <= npm <= 0.20  # 10-20% net margin

        # Test operating margin
        om, _, _ = compute_metric('operating_margin', income_statement, {}, {})
        expected_om = 14000000000000 / 70000000000000
        assert om == pytest.approx(expected_om, rel=0.001)


class TestGoldenOutputsConsistency:
    """Test consistency across runs and dict ordering."""

    def test_reproducibility_same_inputs(self):
        """Test that same inputs produce same outputs."""
        income = {
            'net_profit_parent_company': 5000000000000,
            'net_revenue': 50000000000000,
            'year': 2024
        }
        balance = {
            'total_equity': 30000000000000,
            'total_assets': 80000000000000,
            'year': 2024
        }

        # Run multiple times
        results = []
        for _ in range(5):
            roe, _, _ = compute_metric('roe', income, balance, {})
            results.append(roe)

        # All results should be identical
        assert all(r == results[0] for r in results)

    def test_dict_key_order_doesnt_matter(self):
        """Test that dict key order doesn't affect results."""
        base_income = {
            'net_profit_parent_company': 5000000000000,
            'year': 2024,
            'revenue': 50000000000000,
            'extra_field': 123  # Extra field shouldn't matter
        }

        base_balance = {
            'total_equity': 30000000000000,
            'year': 2024,
            'another_field': 456
        }

        # Create reordered versions
        income_reordered1 = dict(reversed(list(base_income.items())))
        income_reordered2 = {'year': 2024, 'net_profit_parent_company': 5000000000000}
        income_reordered3 = {'net_profit_parent_company': 5000000000000, 'year': 2024}

        balance_reordered = dict(reversed(list(base_balance.items())))

        # All should produce same ROE
        roe1, _, _ = compute_metric('roe', base_income, base_balance, {})
        roe2, _, _ = compute_metric('roe', income_reordered1, balance_reordered, {})
        roe3, _, _ = compute_metric('roe', income_reordered2, base_balance, {})
        roe4, _, _ = compute_metric('roe', income_reordered3, base_balance, {})

        assert roe1 == roe2 == roe3 == roe4

    def test_formula_stability(self):
        """Test that formulas remain stable."""
        # Formula strings should not change unexpectedly
        from analysis.reconciliation import compute_metric

        income = {'net_profit_parent_company': 5000000000000}
        balance = {'total_equity': 30000000000000}

        _, _, formula_roe = compute_metric('roe', income, balance, {})
        _, _, formula_roa = compute_metric('roa', income, balance, {})

        # These formulas should be stable
        assert formula_roe == "net_profit_parent_company / equity_total"
        assert formula_roa == "net_profit_parent_company / total_assets"

    def test_metric_classification_stability(self):
        """Test that metric type classifications remain stable."""
        from analysis.reconciliation import METRIC_TYPES

        # These classifications should not change
        assert METRIC_TYPES['roe'] == 'ratio'
        assert METRIC_TYPES['roa'] == 'ratio'
        assert METRIC_TYPES['net_profit_margin'] == 'margin'
        assert METRIC_TYPES['gross_margin'] == 'margin'
        assert METRIC_TYPES['current_ratio'] == 'ratio'
        assert METRIC_TYPES['debt_to_equity'] == 'leverage'

    def test_tolerance_stability(self):
        """Test that tolerances remain stable."""
        from analysis.reconciliation import DEFAULT_TOLERANCES

        # Tolerances should not change
        assert DEFAULT_TOLERANCES['ratio'] == 0.05
        assert DEFAULT_TOLERANCES['margin'] == 0.03
        assert DEFAULT_TOLERANCES['leverage'] == 0.05
        assert DEFAULT_TOLERANCES['turnover'] == 0.05


class TestGoldenOutputsCrossValidation:
    """Cross-validate metrics against each other."""

    def test_roe_roa_relationship(self):
        """Test ROE and ROA have reasonable relationship."""
        # ROE should generally be > ROA (unless equity < assets, which is unusual)
        income = {'net_profit_parent_company': 5000000000000}
        balance = {
            'total_equity': 30000000000000,
            'total_assets': 80000000000000
        }

        roe, _, _ = compute_metric('roe', income, balance, {})
        roa, _, _ = compute_metric('roa', income, balance, {})

        # ROE > ROA when equity < assets (normal case)
        assert roe > roa

    def test_margin_relationships(self):
        """Test gross margin >= net margin (typically)."""
        income = {
            'net_profit_parent_company': 5000000000000,
            'gross_profit': 15000000000000,
            'net_revenue': 50000000000000
        }

        gm, _, _ = compute_metric('gross_margin', income, {}, {})
        npm, _, _ = compute_metric('net_profit_margin', income, {}, {})

        # Gross margin should be >= net margin (after expenses)
        assert gm >= npm


# Expected outputs registry (for documentation and regression tracking)
GOLDEN_OUTPUTS = {
    'FPT': {
        'year': 2024,
        'roe_range': (0.25, 0.30),
        'roa_range': (0.15, 0.20),
        'net_margin_range': (0.20, 0.25)
    },
    'VCB': {
        'year': 2024,
        'roe_range': (0.20, 0.25),
        'roa_range': (0.018, 0.022),
        'sector': 'banking'
    },
    'HPG': {
        'year': 2024,
        'roe_range': (0.12, 0.16),
        'net_margin_range': (0.08, 0.12),
        'gross_margin_range': (0.18, 0.22),
        'sector': 'steel'
    },
    'MWG': {
        'year': 2024,
        'asset_turnover_min': 2.5,
        'current_ratio_range': (1.5, 2.0),
        'sector': 'retail'
    },
    'GAS': {
        'year': 2024,
        'roe_range': (0.17, 0.20),
        'net_margin_range': (0.12, 0.15),
        'sector': 'energy'
    }
}


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
