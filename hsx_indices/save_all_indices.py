#!/usr/bin/env python3
"""
Script to save all VN index constituents data
"""
import pandas as pd
import json
from datetime import datetime

# VNREAL Data from TradingView
vnreal_data = {
    'ticker': [
        'VIC', 'VHM', 'BCM', 'VRE', 'KDH', 'KBC', 'VPI', 'SIP', 'PDR', 'DXG',
        'NLG', 'SJS', 'KOS', 'HDC', 'DXS', 'CRE', 'QCG', 'SCR', 'ASM', 'AGG',
        'KHG', 'NBB', 'SGR', 'NTL', 'HQC', 'LHG', 'HPX', 'D2D', 'TDC', 'SSZ',
        'ITC', 'HTN', 'TEG', 'VPH', 'LDG', 'FIR', 'CCL', 'HAR', 'TDH', 'PTL', 'DTA'
    ],
    'company_name_en': [
        'VINGROUP JOINT STOCK COMPANY',
        'VINHOMES JOINT STOCK COMPANY',
        'TCT DT VA PT CN - CTCP',
        'VINCOM RETAIL JOINT STOCK COMPANY',
        'KHANG DIEN HOUSE TRADING AND INVESTMENT JOINT STOCK COMPANY',
        'KINH BAC CITY DEVELOPMENT HOLDING CORPORATION',
        'CTCP DT VAN PHU - INVEST',
        'CTCP DAU TU SAI GON VRG',
        'PHAT DAT REAL ESTATE DEVELOPMENT CORP',
        'DAT XANH GROUP JOINT STOCK COMPANY',
        'NAM LONG INVESTMENT CORPORATION',
        'SONG DA URBAN & INDUSTRIAL ZONE INVESTMENT AND DEVELOPMENT JOINT STOCK COMPANY',
        'CTCP KOSY',
        'BA RIA - VUNG TAU HOUSE DEVELOPMENT JOINT STOCK COMPANY',
        'CTCP DICH VU BDS DAT XANH',
        'CTCP BDS THE KY',
        'QUOC CUONG GIA LAI JOINT STOCK COMPANY',
        'SAI GON THUONG TIN REAL ESTATE JOINT STOCK COMPANY',
        'SAO MAI GROUP CORPORATION',
        'CTCP DTPT BDS AN GIA',
        'CTCP TD KHAI HOAN LAND',
        '577 INVESTMENT CORPORATION',
        'SAIGON REAL - ESTATE JOINT STOCK COMPANY',
        'TU LIEM URBAN DEVELOPMENT JOINT STOCK COMPANY',
        'HOANG QUAN CONSULTING - TRADING - SERVICE REAL ESTATE CORPORATION',
        'LONG HAU CORPORATION',
        'CTCP DAU TU HAI PHAT',
        'INDUSTRIAL URBAN DEVELOPMENT JOINT STOCK CORPORATION NO.2',
        'BINH DUONG TRADE AND DEVELOPMENT JOINT STOCK COMPANY',
        'SONADEZI LONG THANH SHAREHOLDING COMPANY',
        'INVESTMENT AND TRADING OF REAL ESTATE JOINT STOCK COMPANY',
        'CTCP HUNG THINH INCONS',
        'TECGROUP JOINT STOCK COMPANY',
        'VAN PHAT HUNG CORPORATION',
        'LDG INVESTMENT JOINT STOCK COMPANY',
        'CTCP DIA OC FIRST REAL',
        'CUU LONG PETRO URBAN DEVELOPMENT AND INVESTMENT CORPORATION',
        'AN DUONG THAO DIEN REAL ESTATE TRADING INVESTMENT JOINT STOCK COMPANY',
        'THU DUC HOUSING DEVELOPMENT CORPORATION',
        'PETRO CAPITAL & INFRASTRUCTURE INVESTMENT JOINT STOCK COMPANY',
        'DA TAM JOINT STOCK COMPANY'
    ]
}

# Import VN30 data
vn30_tickers = [
    'VCB', 'BID', 'CTG', 'VHM', 'VIC', 'TCB', 'FPT', 'HPG', 'GAS', 'VPB',
    'MBB', 'GVR', 'VNM', 'ACB', 'LPB', 'MSN', 'MWG', 'BCM', 'HDB', 'STB',
    'SAB', 'VIB', 'SSI', 'VJC', 'PLX', 'VRE', 'SHB', 'TPB', 'BVH', 'POW'
]

def save_vnreal_data():
    """Save VNREAL constituents data to CSV and JSON"""

    # Create DataFrame
    df = pd.DataFrame(vnreal_data)

    # Add index info
    df['index_code'] = 'VNREAL'
    df['index_name'] = 'VN Real Estate Index - Chỉ số bất động sản'
    df['exchange'] = 'HSX'
    df['sector'] = 'Real Estate'
    df['updated_date'] = datetime.now().strftime('%Y-%m-%d')

    # Reorder columns
    df = df[['ticker', 'company_name_en', 'sector', 'index_code', 'index_name', 'exchange', 'updated_date']]

    # Save to CSV
    csv_file = "hsx_indices/constituents/VNREAL_constituents.csv"
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"Saved to {csv_file}")

    # Save to JSON
    json_file = "hsx_indices/constituents/VNREAL_constituents.json"
    df.to_json(json_file, orient='records', force_ascii=False, indent=2)
    print(f"Saved to {json_file}")

    # Display summary
    print(f"\n=== VNREAL Index Constituents ({len(df)} stocks) ===")
    print(df[['ticker', 'company_name_en']].to_string())

    return df


def create_summary():
    """Create summary file with all indices"""

    # Load VN30 data
    vn30_df = pd.read_csv("hsx_indices/constituents/VN30_constituents.csv")

    # Load VNREAL data
    vnreal_df = pd.read_csv("hsx_indices/constituents/VNREAL_constituents.csv")

    # Create summary
    summary_data = []

    # VN30
    summary_data.append({
        'index_code': 'VN30',
        'index_name': 'VN30 Index - Chỉ số 30 công ty lớn nhất',
        'num_stocks': len(vn30_df),
        'tickers': ', '.join(vn30_df['ticker'].tolist()),
        'exchange': 'HSX'
    })

    # VNREAL
    summary_data.append({
        'index_code': 'VNREAL',
        'index_name': 'VN Real Estate Index - Chỉ số bất động sản',
        'num_stocks': len(vnreal_df),
        'tickers': ', '.join(vnreal_df['ticker'].tolist()),
        'exchange': 'HSX'
    })

    # Add other indices (empty for now)
    other_indices = [
        ('VNFIN', 'VN Finance Index - Chỉ số tài chính', 0),
        ('VNUTIL', 'VN Utilities Index - Chỉ số tiện ích', 0),
        ('VNENER', 'VN Energy Index - Chỉ số năng lượng', 0),
        ('VNMAT', 'VN Materials Index - Chỉ số vật liệu', 0),
        ('VNIND', 'VN Industrials Index - Chỉ số công nghiệp', 0),
        ('VNCON', 'VN Consumer Staples Index - Chỉ số hàng tiêu dùng thiết yếu', 0),
        ('VNDIS', 'VN Consumer Discretionary Index - Chỉ số hàng tiêu dùng xa xỉ', 0),
        ('VNHEAL', 'VN Healthcare Index - Chỉ số y tế', 0),
        ('VNTech', 'VN Technology Index - Chỉ số công nghệ', 0),
        ('VNMID', 'VN Mid Cap Index - Chỉ số vốn hóa trung bình', 0),
        ('VNSML', 'VN Small Cap Index - Chỉ số vốn hóa nhỏ', 0),
        ('VNALL', 'VN All Share - Chỉ số tất cả cổ phiếu', 0),
    ]

    for code, name, num in other_indices:
        summary_data.append({
            'index_code': code,
            'index_name': name,
            'num_stocks': num,
            'tickers': 'N/A',
            'exchange': 'HSX'
        })

    # Create summary DataFrame
    summary_df = pd.DataFrame(summary_data)

    # Save summary
    summary_df.to_csv("hsx_indices/constituents/all_indices_summary.csv", index=False, encoding='utf-8-sig')
    summary_df.to_json("hsx_indices/constituents/all_indices_summary.json", orient='records', force_ascii=False, indent=2)

    print("\n" + "="*80)
    print("SUMMARY OF ALL HSX INDICES")
    print("="*80)
    print(summary_df.to_string())
    print(f"\nTotal indices: {len(summary_df)}")
    print(f"Indices with constituent data: {summary_df[summary_df['num_stocks'] > 0]['num_stocks'].count()}")

    return summary_df


if __name__ == "__main__":
    print("Saving VNREAL data...")
    save_vnreal_data()

    print("\nCreating summary...")
    create_summary()

    print("\nDone! Check hsx_indices/constituents/ folder for all files.")
