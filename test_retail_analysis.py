#!/usr/bin/env python3
"""
Test script for Retail Analysis Module

This script demonstrates the retail analysis functionality with sample data.
"""

import sys
from pathlib import Path

# Add the webapp directory to the path
webapp_dir = Path(__file__).parent / "webapp"
sys.path.insert(0, str(webapp_dir))

from analysis.retail_analysis import analyze_retail


def test_sample_retail_company():
    """Test with sample retail company data (similar to MWG - Mobile World Group)"""

    # Sample financial ratios
    financial_ratios = {
        "operating_margin": 0.058,  # 5.8%
        "days_sales_outstanding": 12.0,  # 12 days
        "days_payable_outstanding": 45.0,  # 45 days
    }

    # Sample balance sheet (in billions VND)
    balance_sheet = {
        "current_assets": 25000,
        "current_liabilities": 18000,
        "inventory": 8000,
        "inventory_previous": 7500,
        "total_assets": 35000,
        "total_assets_previous": 32000,
        "leasehold_improvements": 1500,
    }

    # Sample income statement (in billions VND)
    income_statement = {
        "revenue": 120000,
        "cost_of_goods_sold": 102000,  # 85% of revenue
        "net_income": 2400,  # 2% net margin
        "selling_expense": 8000,
        "admin_expense": 2000,
    }

    # Perform analysis
    result = analyze_retail(
        financial_ratios=financial_ratios,
        balance_sheet=balance_sheet,
        income_statement=income_statement,
        segment="electronics"  # MWG is electronics/retail
    )

    # Print results
    print("=" * 80)
    print("RETAIL INDUSTRY ANALYSIS - Sample Electronics Retailer")
    print("=" * 80)
    print()

    # 1. Inventory Metrics
    print("1. INVENTORY METRICS")
    print("-" * 80)
    inv = result["inventory_metrics"]
    print(f"   Inventory Turnover: {inv['inventory_turnover']:.2f}x")
    print(f"   Rating: {inv['rating']['rating']} ({inv['rating']['label_en']})")
    print(f"   Days Sales of Inventory: {inv['days_sales_inventory']:.1f} days")
    print(f"   DSI Rating: {inv['dsi_rating']['rating']}")
    print()

    # 2. Margin Metrics
    print("2. MARGIN METRICS")
    print("-" * 80)
    mar = result["margin_metrics"]
    print(f"   Gross Margin: {mar['gross_margin_pct']:.1f}%")
    print(f"   Rating: {mar['gross_margin_rating']['rating']}")
    print(f"   Benchmark: {mar['gross_margin_rating']['benchmark']}")
    print(f"   Net Margin: {mar['net_margin_pct']:.1f}%")
    print(f"   Rating: {mar['net_margin_rating']['rating']}")
    print(f"   Operating Margin: {mar['operating_margin_pct']:.1f}%")
    print(f"   Rating: {mar['operating_margin_rating']['rating']}")
    print()

    # 3. Working Capital
    print("3. WORKING CAPITAL EFFICIENCY")
    print("-" * 80)
    wc = result["working_capital_metrics"]
    print(f"   Working Capital: {wc['working_capital']:,.0f} billion VND")
    print(f"   WC to Revenue: {wc['wc_to_sales_pct']:.1f}%")
    print(f"   Rating: {wc['rating']['rating']}")
    print(f"   {wc['rating']['interpretation']}")
    print()

    # 4. SG&A Efficiency
    print("4. SG&A EFFICIENCY")
    print("-" * 80)
    sga = result["sga_metrics"]
    print(f"   SG&A Total: {sga['sga_total']:,.0f} billion VND")
    print(f"   SG&A to Revenue: {sga['sga_to_revenue_pct']:.1f}%")
    print(f"   Rating: {sga['rating']['rating']}")
    print(f"   Note: {sga['rating']['note']}")
    print()

    # 5. Cash Conversion Cycle
    print("5. CASH CONVERSION CYCLE")
    print("-" * 80)
    ccc = result["cash_conversion_metrics"]
    print(f"   DSO: {ccc['dso']:.1f} days")
    print(f"   DIO: {ccc['dio']:.1f} days")
    print(f"   DPO: {ccc['dpo']:.1f} days")
    print(f"   CCC: {ccc['ccc']:.1f} days")
    print(f"   Rating: {ccc['rating']['rating']}")
    print(f"   {ccc['rating']['interpretation']}")
    print()

    # 6. Asset Turnover
    print("6. ASSET TURNOVER")
    print("-" * 80)
    at = result["asset_turnover_metrics"]
    print(f"   Asset Turnover: {at['asset_turnover']:.2f}x")
    print(f"   Rating: {at['rating']['rating']}")
    print()

    # 7. Overall Efficiency Score
    print("7. RETAIL EFFICIENCY SCORE")
    print("-" * 80)
    score = result["efficiency_score"]
    print(f"   Total Score: {score['total_score']}/{score['max_score']}")
    print(f"   Overall Rating: {score['overall_rating']} ({score['overall_rating_en']})")
    print()
    print("   Components:")
    for comp_name, comp_data in score["components"].items():
        print(f"      {comp_name.replace('_', ' ').title()}: {comp_data['score']}/{comp_data['max']} (weight: {comp_data['weight_pct']}%)")
    print()

    print("=" * 80)
    print("Analysis Complete!")
    print("=" * 80)


def test_missing_data():
    """Test handling of missing data"""

    print("\n" + "=" * 80)
    print("TESTING MISSING DATA HANDLING")
    print("=" * 80)

    # Minimal data with many missing fields
    financial_ratios = {}
    balance_sheet = {"inventory": 1000, "current_assets": 5000}
    income_statement = {"revenue": 10000}

    result = analyze_retail(
        financial_ratios=financial_ratios,
        balance_sheet=balance_sheet,
        income_statement=income_statement
    )

    print("\nHandled missing data gracefully:")
    print(f"  Inventory Turnover: {result['inventory_metrics']['inventory_turnover']}")
    print(f"  Gross Margin: {result['margin_metrics']['gross_margin']}")
    print(f"  Efficiency Score: {result['efficiency_score']['total_score']}")
    print()


if __name__ == "__main__":
    test_sample_retail_company()
    test_missing_data()
