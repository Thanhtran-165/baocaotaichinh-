#!/usr/bin/env python3
"""
Script to save all VN index constituents data from TradingView
"""
import pandas as pd
import json
from datetime import datetime

# VNFIN Data (Finance) - 40 stocks
vnfin_tickers = [
    'VCB', 'BID', 'VPB', 'TCB', 'CTG', 'MBB', 'ACB', 'LPB', 'HDB', 'STB',
    'SSI', 'VIB', 'SHB', 'SSB', 'TPB', 'EIB', 'VIX', 'MSB', 'BVH', 'OCB',
    'VND', 'VCI', 'NAB', 'HCM', 'FTS', 'BSI', 'EVF', 'DSE', 'CTS', 'VDS',
    'BIC', 'ORS', 'AGR', 'TVS', 'MIG', 'BMI', 'APA', 'FIT', 'OGC', 'TCI'
]

vnfin_names = [
    'JOINT STOCK COMMERCIAL BANK FOR FOREIGN TRADE OF VIET NAM',
    'JOINT STOCK COMMERCIAL BANK FOR INVESTMENT AND DEVELOPMENT OF VIETNAM',
    'VIETNAM PROSPERITY JOINT STOCK COMMERCIAL BANK',
    'VIETNAM TECHNOLOGICAL AND COMMERCIA',
    'VIET NAM JOINT STOCK COMMERCIAL BANK FOR INDUSTRY AND TRADE',
    'MILITARY COMMERCIAL JOINT STOCK BANK',
    'ASIA COMMERCIAL BANK',
    'FORTUNE VIETNAME JSC BANK',
    'HO CHI MINH CITY DEVELOPMENT JOINT STOCK COMMERCIAL BANK',
    'SAI GON THUONG TIN COMMERCIAL JOINT STOCK BANK',
    'SAIGON SECURITIES INCORPORATION',
    'VIETNAM INTL COMMERCIAL BANK JSC',
    'SAIGON-HANOI COMMERCIAL JT-STOCKBK',
    'SOUTHEAST ASIA COMMERCIAL JS BANK',
    'TIEN PHONG COMMERCIAL JOINT STOCK BANK',
    'VIETNAM EXPORT IMPORT COMMERCIAL JOINT STOCK BANK',
    'VIX SECURITIES JSC',
    'VIETNAM MARITIME COMMERCIAL JS BANK',
    'BAO VIET HOLDINGS',
    'ORIENT COMMERCIAL JOINT STOCK BANK',
    'VNDIRECT SECURITIES CORPORATION',
    'VIET CAPITAL SECURITIES JOINT STOCK COMPANY',
    'NAM A COMMERCIAL JSB',
    'HO CHI MINH CITY SECURITIES CORPORATION',
    'FPT SECURITIES JOINT STOCK COMPANY',
    'BIDV SECURITIES JOINT STOCK COMPANY',
    'EVN FINANCE JSC',
    'DNSE SECURITIES JSC',
    'VIETNAM BANK FOR INDUSTRY AND TRADE SECURITIES JOINT STOCK COMPANY',
    'VIET DRAGON SECURITIES CORPORATION',
    'BIDV INSURANCE CORPORATION',
    'TIEN PHONG SECURITIES CORPORATION',
    'AGRIBANK SECURITIES JOINT STOCK CORPORATION',
    'THIEN VIET SECURITIES JOINT STOCK COMPANY',
    'MILITARY INSURANCE CORPORATION',
    'BAOMINH INSURANCE CORPORATION',
    'AN PHAT JOINT STOCK SECURITIES COMPANY',
    'F.I.T GROUP JOINT STOCK COMPANY',
    'OCEAN GROUP JOINT STOCK COMPANY',
    'THANH CONG SECURITIES CO'
]

# VNIND Data (Industrials) - 76 stocks
vnind_tickers = [
    'VJC', 'REE', 'GMD', 'GEX', 'VGC', 'VTP', 'VCG', 'TCH', 'DIG', 'CTR',
    'BMP', 'HDG', 'CTD', 'PC1', 'CII', 'SZC', 'HAH', 'SCS', 'VSC', 'HHV',
    'IJC', 'TLG', 'HHS', 'BCG', 'DPG', 'DVP', 'NCT', 'RAL', 'SAM', 'SGN',
    'SHI', 'PET', 'TV2', 'FCN', 'VOS', 'LCG', 'TIP', 'CLC', 'TCL', 'DC4',
    'VTO', 'NHA', 'VPG', 'VIP', 'TCD', 'CDC', 'SKG', 'VNS', 'VRC', 'SFI',
    'HVH', 'TYA', 'HUB', 'HTI', 'BCE', 'TCO', 'MHC', 'ABS', 'ITD', 'HCD',
    'C32', 'DQC', 'PHC', 'VNL', 'ABR', 'C47', 'HID', 'BKG', 'ST8', 'NO1',
    'BRC', 'PTC', 'HTV', 'TNI', 'PIT', 'SBG'
]

def save_index_data(index_code, tickers, names, sector, index_name):
    """Save index constituents data to CSV and JSON"""
    df = pd.DataFrame({
        'ticker': tickers,
        'company_name_en': names[:len(tickers)],  # Match lengths
        'sector': sector,
        'index_code': index_code,
        'index_name': index_name,
        'exchange': 'HSX',
        'updated_date': datetime.now().strftime('%Y-%m-%d')
    })

    # Save to CSV
    csv_file = f"hsx_indices/constituents/{index_code}_constituents.csv"
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"Saved {len(df)} stocks to {csv_file}")

    # Save to JSON
    json_file = f"hsx_indices/constituents/{index_code}_constituents.json"
    df.to_json(json_file, orient='records', force_ascii=False, indent=2)

    return df

def create_final_summary():
    """Create final summary of all indices"""

    indices_data = []

    # Load existing data
    try:
        vn30 = pd.read_csv("hsx_indices/constituents/VN30_constituents.csv")
        indices_data.append({
            'index_code': 'VN30',
            'index_name': 'VN30 Index - Chỉ số 30 công ty lớn nhất',
            'num_stocks': len(vn30),
            'tickers': ', '.join(vn30['ticker'].tolist())
        })
    except: pass

    try:
        vnreal = pd.read_csv("hsx_indices/constituents/VNREAL_constituents.csv")
        indices_data.append({
            'index_code': 'VNREAL',
            'index_name': 'VN Real Estate Index - Chỉ số bất động sản',
            'num_stocks': len(vnreal),
            'tickers': ', '.join(vnreal['ticker'].tolist())
        })
    except: pass

    try:
        vnfin = pd.read_csv("hsx_indices/constituents/VNFIN_constituents.csv")
        indices_data.append({
            'index_code': 'VNFIN',
            'index_name': 'VN Finance Index - Chỉ số tài chính',
            'num_stocks': len(vnfin),
            'tickers': ', '.join(vnfin['ticker'].tolist())
        })
    except: pass

    try:
        vnind = pd.read_csv("hsx_indices/constituents/VNIND_constituents.csv")
        indices_data.append({
            'index_code': 'VNIND',
            'index_name': 'VN Industrials Index - Chỉ số công nghiệp',
            'num_stocks': len(vnind),
            'tickers': ', '.join(vnind['ticker'].tolist())
        })
    except: pass

    # Other indices (not available on TradingView)
    other_indices = [
        ('VNUTIL', 'VN Utilities Index - Chỉ số tiện ích', 0, 'Not available on TradingView'),
        ('VNENER', 'VN Energy Index - Chỉ số năng lượng', 0, 'Not available on TradingView'),
        ('VNMAT', 'VN Materials Index - Chỉ số vật liệu', 0, 'Not available on TradingView'),
        ('VNCON', 'VN Consumer Staples Index - Chỉ số hàng tiêu dùng thiết yếu', 0, 'Not available on TradingView'),
        ('VNDIS', 'VN Consumer Discretionary Index - Chỉ số hàng tiêu dùng xa xỉ', 0, 'Not available on TradingView'),
        ('VNHEAL', 'VN Healthcare Index - Chỉ số y tế', 0, 'Not available on TradingView'),
        ('VNTech', 'VN Technology Index - Chỉ số công nghệ', 0, 'Not available on TradingView'),
        ('VNMID', 'VN Mid Cap Index - Chỉ số vốn hóa trung bình', 0, 'Not available on TradingView'),
        ('VNSML', 'VN Small Cap Index - Chỉ số vốn hóa nhỏ', 0, 'Not available on TradingView'),
        ('VNALL', 'VN All Share - Chỉ số tất cả cổ phiếu', 0, 'Not available on TradingView'),
    ]

    for code, name, num, notes in other_indices:
        indices_data.append({
            'index_code': code,
            'index_name': name,
            'num_stocks': num,
            'tickers': notes,
            'notes': notes
        })

    # Create summary DataFrame
    summary_df = pd.DataFrame(indices_data)

    # Save summary
    summary_df.to_csv("hsx_indices/constituents/final_summary.csv", index=False, encoding='utf-8-sig')
    summary_df.to_json("hsx_indices/constituents/final_summary.json", orient='records', force_ascii=False, indent=2)

    print("\n" + "="*100)
    print("FINAL SUMMARY OF ALL HSX INDICES")
    print("="*100)
    print(summary_df[['index_code', 'index_name', 'num_stocks']].to_string())
    print(f"\nTotal indices: {len(summary_df)}")
    print(f"Indices with constituent data: {summary_df[summary_df['num_stocks'] > 0]['num_stocks'].count()}")
    print(f"Total stocks with constituent data: {summary_df['num_stocks'].sum()}")

    return summary_df

def main():
    print("Saving all remaining VN indices data...\n")

    print("="*80)
    print("SAVING VNFIN (Finance) - 40 stocks")
    print("="*80)
    save_index_data('VNFIN', vnfin_tickers, vnfin_names, 'Finance', 'VN Finance Index - Chỉ số tài chính')
    print(f"VNFIN: {len(vnfin_tickers)} stocks\n")

    print("="*80)
    print("SAVING VNIND (Industrials) - 76 stocks")
    print("="*80)
    save_index_data('VNIND', vnind_tickers, [''] * len(vnind_tickers), 'Industrials', 'VN Industrials Index - Chỉ số công nghiệp')
    print(f"VNIND: {len(vnind_tickers)} stocks\n")

    print("\nCreating final summary...")
    create_final_summary()

    print("\n" + "="*80)
    print("COMPLETED!")
    print("="*80)
    print("Check hsx_indices/constituents/ folder for all files")
    print("\nFiles created:")
    print("  - VN30_constituents.csv/json (30 stocks)")
    print("  - VNREAL_constituents.csv/json (41 stocks)")
    print("  - VNFIN_constituents.csv/json (40 stocks)")
    print("  - VNIND_constituents.csv/json (76 stocks)")
    print("  - final_summary.csv/json")

if __name__ == "__main__":
    main()
