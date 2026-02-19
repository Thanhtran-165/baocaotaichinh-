#!/usr/bin/env python3
"""
Test script for Real Estate Analysis Module

Script này kiểm tra chức năng của module phân tích BĐS
"""

import sys
sys.path.insert(0, "/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính")

from webapp.analysis.realestate_analysis import analyze_real_estate_company


def test_realestate_analysis():
    """Test phân tích BĐS với dữ liệu mẫu"""

    # Dữ liệu mẫu cho một công ty BĐS
    financial_ratios = {
        "debt_to_equity": 1.8,
        "interest_coverage_ratio": 2.5,
        "current_ratio": 1.2,
        "gross_margin": 35.5,
        "roe": 12.0,
        "net_profit_margin": 15.0
    }

    balance_sheet = {
        "total_assets": 5000_000_000_000,  # 5000 tỷ VND
        "inventory": 2800_000_000_000,  # 2800 tỷ VND (56% - bình thường cho BĐS)
        "asset_current": 3200_000_000_000,
        "cash_and_equivalents": 400_000_000_000,  # 400 tỷ VND
        "liabilities_total": 3200_000_000_000,
        "liabilities_current": 1800_000_000_000,
        "liabilities_non_current": 1400_000_000_000,
        "equity_total": 1800_000_000_000,
        "asset_non_current": 1800_000_000_000
    }

    income_statement = {
        "net_revenue": 1200_000_000_000,  # 1200 tỷ VND
        "gross_profit": 426_000_000_000,
        "operating_profit": 180_000_000_000,
        "financial_expense": 72_000_000_000,
        "profit_before_tax": 180_000_000_000,
        "net_profit": 144_000_000_000,
        "revenue_growth": 15.5,
        "profit_growth": 12.0
    }

    cash_flow = {
        "net_cash_from_operating_activities": 350_000_000_000,
        "increase_decrease_receivables": 50_000_000_000,
        "increase_decrease_inventory": -200_000_000_000,
        "increase_decrease_payables": 80_000_000_000,
        "purchase_purchase_fixed_assets": -150_000_000_000,
        "net_cash_from_investing_activities": -300_000_000_000,
        "net_cash_from_financing_activities": 200_000_000_000,
        "net_cash_flow_period": 50_000_000_000
    }

    # Thực hiện phân tích
    print("=" * 80)
    print("PHÂN TÍCH DOANH NGHIỆP BẤT ĐỘNG SẢN")
    print("=" * 80)
    print()

    result = analyze_real_estate_company(
        financial_ratios=financial_ratios,
        balance_sheet=balance_sheet,
        income_statement=income_statement,
        cash_flow=cash_flow
    )

    # Hiển thị kết quả
    print("1. TỶ LỆ HÀNG TỒN KHO/TỔNG TÀI SẢN")
    print("-" * 80)
    inv_assets = result["metrics"]["inventory_to_total_assets"]
    print(f"   Giá trị: {inv_assets['value']:.2%}" if inv_assets['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {inv_assets['rating']}")
    print(f"   Mô tả: {inv_assets['description']}")
    print(f"   Chuẩn: {inv_assets['benchmark']}")
    print()

    print("2. CHẤT LƯỢNG HÀNG TỒN KHO DỰ ÁN")
    print("-" * 80)
    quality = result["metrics"]["project_inventory_quality"]
    inv_total = quality["inventory_to_total"]
    print(f"   {inv_total['label']}: {inv_total['value']:.2%}" if inv_total['value'] else f"   {inv_total['label']}: N/A")
    print(f"   Xếp hạng: {inv_total['rating']}")
    print()
    non_current = quality["non_current_investment_ratio"]
    print(f"   {non_current['label']}: {non_current['value']:.2%}" if non_current['value'] else f"   {non_current['label']}: N/A")
    print(f"   Xếp hạng: {non_current['rating']}")
    print()

    print("3. ĐÒN BẨY NỢ (DEBT/EQUITY)")
    print("-" * 80)
    debt_eq = result["metrics"]["debt_to_equity"]
    print(f"   Giá trị: {debt_eq['value']:.2f}x" if debt_eq['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {debt_eq['rating']}")
    print(f"   Mô tả: {debt_eq['description']}")
    print(f"   Chuẩn: {debt_eq['benchmark']}")
    print()

    print("4. THANH KHOẢN: TIỀN MẶT/NỢ NGẮN HẠN")
    print("-" * 80)
    cash_debt = result["metrics"]["cash_to_st_debt"]
    print(f"   Giá trị: {cash_debt['value']:.2f}x" if cash_debt['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {cash_debt['rating']}")
    print(f"   Mô tả: {cash_debt['description']}")
    print(f"   Chuẩn: {cash_debt['benchmark']}")
    print()

    print("5. KHẢ NĂNG CHI TRẢ LÃI VAY (INTEREST COVERAGE)")
    print("-" * 80)
    int_cov = result["metrics"]["interest_coverage"]
    print(f"   Giá trị: {int_cov['value']:.2f}x" if int_cov['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {int_cov['rating']}")
    print(f"   Mô tả: {int_cov['description']}")
    print(f"   Chuẩn: {int_cov['benchmark']}")
    print()

    print("6. BIÊN LỢI NHUẬN GỘP (GROSS MARGIN)")
    print("-" * 80)
    gm = result["metrics"]["gross_margin"]
    print(f"   Giá trị: {gm['value']:.1f}%" if gm['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {gm['rating']}")
    print(f"   Mô tả: {gm['description']}")
    print(f"   Chuẩn: {gm['benchmark']}")
    print()

    print("7. MẪU HÌNH GHI NHẬN DOANH THU")
    print("-" * 80)
    pattern = result["metrics"]["revenue_recognition_pattern"]
    print(f"   Doanh thu: {pattern['revenue']:,.0f} tỷ VND" if pattern['revenue'] else "   Doanh thu: N/A")
    print(f"   Tăng trưởng: {pattern['revenue_growth']:.1f}%" if pattern['revenue_growth'] else "   Tăng trưởng: N/A")
    print(f"   Dòng tiền HĐKD: {pattern['operating_cash_flow']:,.0f} tỷ VND" if pattern['operating_cash_flow'] else "   Dòng tiền HĐKD: N/A")
    print(f"   Phân tích: {pattern['pattern_analysis']}")
    print()

    print("8. VỐN LƯU ĐỘNG (WORKING CAPITAL)")
    print("-" * 80)
    wc = result["metrics"]["working_capital"]
    print(f"   Giá trị: {wc['value']:,.0f} tỷ VND" if wc['value'] else "   Giá trị: N/A")
    print(f"   Xếp hạng: {wc['rating']}")
    print(f"   Mô tả: {wc['description']}")
    print(f"   Chuẩn: {wc['benchmark']}")
    print()

    print("9. ĐIỂM SỨC KHỎE BĐS (RE HEALTH SCORE)")
    print("=" * 80)
    health = result["health_score"]
    print(f"   Tổng điểm: {health['total_score']:.1f}/{health['max_score']}")
    print(f"   Xếp hạng: {health['overall_rating']}")
    print(f"   Mô tả: {health['overall_description']}")
    print()
    print("   Thành phần:")
    for component, score in health["component_scores"].items():
        max_score = health["component_max_scores"][component]
        print(f"   - {component.capitalize()}: {score:.1f}/{max_score}")

    print()
    print("10. TÓM TẮT")
    print("=" * 80)
    summary = result["summary"]
    print(f"   {summary['title']}")
    print()
    print("   Điểm mạnh:")
    for strength in summary["key_strengths"]:
        print(f"   • {strength}")
    print()
    print("   Rủi ro:")
    for risk in summary["key_risks"]:
        print(f"   • {risk}")
    print()
    print("   Khuyến nghị:")
    for rec in summary["recommendations"]:
        print(f"   • {rec}")
    print()

    print("=" * 80)
    print("PHÂN TÍCH HOÀN TẤT")
    print("=" * 80)


if __name__ == "__main__":
    test_realestate_analysis()
