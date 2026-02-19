#!/usr/bin/env python3
"""
Script to parse and save VN30 constituents data from investing.com/tradingview
"""
import pandas as pd
import json
from datetime import datetime

# VN30 Data from TradingView and Investing.com
vn30_data = {
    'ticker': [
        'VCB', 'BID', 'CTG', 'VHM', 'VIC', 'TCB', 'FPT', 'HPG', 'GAS', 'VPB',
        'MBB', 'GVR', 'VNM', 'ACB', 'LPB', 'MSN', 'MWG', 'BCM', 'HDB', 'STB',
        'SAB', 'VIB', 'SSI', 'VJC', 'PLX', 'VRE', 'SHB', 'TPB', 'BVH', 'POW'
    ],
    'company_name_en': [
        'JOINT STOCK COMMERCIAL BANK FOR FOREIGN TRADE OF VIET NAM',
        'JOINT STOCK COMMERCIAL BANK FOR INVESTMENT AND DEVELOPMENT OF VIETNAM',
        'VIET NAM JOINT STOCK COMMERCIAL BANK FOR INDUSTRY AND TRADE',
        'VINHOMES JOINT STOCK COMPANY',
        'VINGROUP JOINT STOCK COMPANY',
        'NH TMCP KY THUONG VN (Techcombank)',
        'FPT CORPORATION',
        'HOA PHAT GROUP JOINT STOCK COMPANY',
        'PETROVIETNAM GAS JOINT STOCK CORPORATION',
        'VIETNAM PROSPERITY JOINT STOCK COMMERCIAL BANK',
        'MILITARY COMMERCIAL JOINT STOCK BANK',
        'TD CN CAO SU VN - CTCP (Vietnam Rubber)',
        'VIET NAM DAIRY PRODUCTS JOINT STOCK COMPANY',
        'NGAN HANG TMCP A CHAU (Asia Commercial Bank)',
        'NHTMCP BUU DIEN LIEN VIET (Lien Viet Post Bank)',
        'MASAN GROUP CORPORATION',
        'MOBILE WORLD INVESTMENT CORPORATION',
        'TCT DT VA PT CN - CTCP (Vietnam Construction Materials)',
        'HO CHI MINH CITY DEVELOPMENT JOINT STOCK COMMERCIAL BANK',
        'SAI GON THUONG TIN COMMERCIAL JOINT STOCK BANK',
        'SAIGON BEER - ALCOHOL - BEVERAGE CORPORATION',
        'NGAN HANG TMCP QUOC TE VN (Vietnam International Bank)',
        'SAIGON SECURITIES INCORPORATION',
        'VIETJET AVIATION JOINT STOCK COMPANY',
        'VIET NAM NATIONAL PETROLEUM GROUP',
        'VINCOM RETAIL JOINT STOCK COMPANY',
        'NH TMCP SAI GON-HA NOI (Saigon Hanoi Bank)',
        'TIEN PHONG COMMERCIAL JOINT STOCK BANK',
        'BAO VIET HOLDINGS',
        'PETROVIETNAM POWER CORPORATION'
    ],
    'company_name_vi': [
        'Ngân hàng Ngoại thương Việt Nam',
        'Ngân hàng Đầu tư và Phát triển Việt Nam',
        'Ngân hàng Công Thương Việt Nam',
        'Công ty Cổ phần Vinhomes',
        'Công ty Cổ phần Tập đoàn Vingroup',
        'Ngân hàng Kỹ thương Việt Nam (Techcombank)',
        'Tập đoàn FPT',
        'Tập đoàn Hòa Phát',
        'Tổng công ty Cổ phần Khí Việt Nam',
        'Ngân hàng Thương mại Cổ phần Vừa và Nhỏ Việt Nam (VPBank)',
        'Ngân hàng Thương mại Cổ phần Quân đội (MBBank)',
        'Tổng công ty Cao su Việt Nam',
        'Công ty Cổ phần Sữa Việt Nam (Vinamilk)',
        'Ngân hàng Thương mại Cổ phần Á Châu (ACB)',
        'Ngân hàng Thương mại Cổ phần Bưu điện Liên Việt (LienVietPostBank)',
        'Tập đoàn Masan',
        'Công ty Cổ phần Đầu tư Thế Giới Di Động (MWG)',
        'Tổng công ty Cổ phần Vật liệu Xây dựng và Xây dựng Lắp máy Việt Nam',
        'Ngân hàng Thương mại Cổ phần Phát triển Thành phố Hồ Chí Minh (HDBank)',
        'Ngân hàng Thương mại Cổ phần Sài Gòn Thương Tín (Sacombank)',
        'Tổng công ty Cổ phần Bia - Rượu - Nước giải khát Sài Gòn (Sabeco)',
        'Ngân hàng Thương mại Cổ phần Quốc tế Việt Nam (VIB)',
        'Công ty Cổ phần Chứng khoán Sài Gòn (SSI)',
        'Công ty Cổ phần Hàng không Vietjet',
        'Tập đoàn Dầu khí Việt Nam',
        'Công ty Cổ phần Vincom Retail',
        'Ngân hàng Thương mại Cổ phần Sài Gòn - Hà Nội (SHB)',
        'Ngân hàng Thương mại Cổ phần Tiền Phong (TPBank)',
        'Tập đoàn Bảo Việt',
        'Tổng công ty Cổ phần Điện lực Dầu khí Việt Nam'
    ],
    'sector': [
        'Finance', 'Finance', 'Finance', 'Real Estate', 'Real Estate', 'Finance',
        'Technology', 'Materials', 'Utilities', 'Finance', 'Finance', 'Materials',
        'Consumer Staples', 'Finance', 'Finance', 'Consumer Staples',
        'Consumer Discretionary', 'Materials', 'Finance', 'Finance',
        'Consumer Staples', 'Finance', 'Finance', 'Transportation', 'Energy',
        'Real Estate', 'Finance', 'Finance', 'Finance', 'Utilities'
    ]
}

def save_vn30_data():
    """Save VN30 constituents data to CSV and JSON"""

    # Create DataFrame
    df = pd.DataFrame(vn30_data)

    # Add index info
    df['index_code'] = 'VN30'
    df['index_name'] = 'VN30 Index - Chỉ số 30 công ty lớn nhất'
    df['exchange'] = 'HSX'
    df['updated_date'] = datetime.now().strftime('%Y-%m-%d')

    # Reorder columns
    df = df[['ticker', 'company_name_en', 'company_name_vi', 'sector', 'index_code', 'index_name', 'exchange', 'updated_date']]

    # Save to CSV
    csv_file = "hsx_indices/constituents/VN30_constituents.csv"
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"Saved to {csv_file}")

    # Save to JSON
    json_file = "hsx_indices/constituents/VN30_constituents.json"
    df.to_json(json_file, orient='records', force_ascii=False, indent=2)
    print(f"Saved to {json_file}")

    # Display the data
    print(f"\n=== VN30 Index Constituents ({len(df)} stocks) ===")
    print(f"{'Ticker':<8} {'Company Name (VI)':<50} {'Sector':<25}")
    print("-" * 85)
    for _, row in df.iterrows():
        print(f"{row['ticker']:<8} {row['company_name_vi']:<50} {row['sector']:<25}")

    return df

if __name__ == "__main__":
    save_vn30_data()
    print(f"\nTotal: 30 stocks in VN30 index")
