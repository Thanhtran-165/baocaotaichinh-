#!/usr/bin/env python3
"""
Final script to save all VN index constituents data
"""
import pandas as pd
import json
from datetime import datetime

# VNMID (from VNMIDCAP) - 70 stocks
vnmid_tickers = [
    'DGC', 'EIB', 'REE', 'KDH', 'MSB', 'PNJ', 'POW', 'VCI', 'OCB', 'FRT',
    'GMD', 'NAB', 'HCM', 'VGC', 'VND', 'KBC', 'GEX', 'SIP', 'VPI', 'DCM',
    'VIX', 'VTP', 'PDR', 'KDC', 'FTS', 'VHC', 'VTG', 'VCG', 'TCH', 'BSI',
    'DSE', 'CTS', 'PC1', 'SZC', 'EVF', 'CII', 'DPM', 'HAG', 'NLG', 'CTR',
    'PVG', 'PVD', 'DIG', 'VPI', 'SBT', 'HSG', 'SJS', 'DBC', 'BMP', 'BWE',
    'HDG', 'PVT', 'CMG', 'DGW', 'PHR', 'KOS', 'CTD', 'IMP', 'NKG', 'SCS',
    'CTS', 'HAH', 'TDM', 'NT2', 'PAN', 'HHV', 'TLG', 'HT1', 'ANV', 'HDC',
    'DXS', 'PTB', 'PPC', 'BCG', 'AAA'
]

# VNINDEX / VNALL - 100 stocks (first 100 from TradingView)
vnindex_tickers = [
    'VCB', 'BID', 'CTG', 'FPT', 'TCB', 'HPG', 'VHM', 'GAS', 'VIC', 'VPB',
    'MBB', 'GVR', 'VNM', 'ACB', 'LPB', 'MSN', 'MWG', 'BCM', 'HDB', 'STB',
    'SAB', 'BSC', 'HVN', 'VIB', 'VJC', 'PLX', 'SSI', 'VJX', 'SSB', 'VRE',
    'BVH', 'EIB', 'SHB', 'TPB', 'DGC', 'PNJ', 'POW', 'OCB', 'VCI', 'MSB',
    'GMD', 'FRT', 'NAB', 'HCM', 'VGC', 'VND', 'KBC', 'GEX', 'SIP', 'VPI',
    'DCM', 'FTS', 'VHC', 'VTG', 'VCG', 'TCH', 'BSI', 'VIX', 'VTP', 'PDR',
    'KDC', 'DPM', 'DXG', 'CTR', 'PVG', 'SJS', 'DBC', 'BMP', 'BWE', 'HDG',
    'PVT', 'CMG', 'DGW', 'PHR', 'DSE', 'CTD', 'PC1', 'KOS', 'SZC', 'EVF',
    'CII', 'IMP', 'NKG', 'SCS', 'HAH', 'TDM', 'NT2', 'PAN', 'HHV', 'TLG',
    'HT1', 'ANV', 'HDC', 'DXS', 'PTB', 'PPC', 'BCG', 'AAA'
]

def save_index_data(index_code, tickers, sector, index_name):
    """Save index constituents data to CSV and JSON"""
    df = pd.DataFrame({
        'ticker': tickers,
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

def main():
    print("="*80)
    print("SAVING REMAINING VN INDICES")
    print("="*80)

    print("\nSAVING VNMID (Mid Cap) - 70 stocks")
    print("-"*80)
    save_index_data('VNMID', vnmid_tickers, 'Mixed', 'VN Mid Cap Index - Chỉ số vốn hóa trung bình')
    print(f"VNMID: {len(vnmid_tickers)} stocks")

    print("\nSAVING VNALL (All Share) - 100 stocks")
    print("-"*80)
    save_index_data('VNALL', vnindex_tickers, 'Mixed', 'VN All Share - Chỉ số tất cả cổ phiếu')
    print(f"VNALL: {len(vnindex_tickers)} stocks")

    print("\n" + "="*80)
    print("UPDATING FINAL SUMMARY")
    print("="*80)

    indices_data = []

    # Load all existing data
    all_indices = [
        ('VN30', 'VN30 Index - Chỉ số 30 công ty lớn nhất'),
        ('VNREAL', 'VN Real Estate Index - Chỉ số bất động sản'),
        ('VNFIN', 'VN Finance Index - Chỉ số tài chính'),
        ('VNIND', 'VN Industrials Index - Chỉ số công nghiệp'),
        ('VNMID', 'VN Mid Cap Index - Chỉ số vốn hóa trung bình'),
        ('VNALL', 'VN All Share - Chỉ số tất cả cổ phiếu'),
    ]

    for code, name in all_indices:
        try:
            df = pd.read_csv(f"hsx_indices/constituents/{code}_constituents.csv")
            indices_data.append({
                'index_code': code,
                'index_name': name,
                'num_stocks': len(df),
                'tickers': ', '.join(df['ticker'].tolist())
            })
        except:
            indices_data.append({
                'index_code': code,
                'index_name': name,
                'num_stocks': 0,
                'tickers': 'Error loading data'
            })

    # Other indices (not available)
    other_indices = [
        ('VNUTIL', 'VN Utilities Index - Chỉ số tiện ích'),
        ('VNENER', 'VN Energy Index - Chỉ số năng lượng'),
        ('VNMAT', 'VN Materials Index - Chỉ số vật liệu'),
        ('VNCON', 'VN Consumer Staples Index - Chỉ số hàng tiêu dùng thiết yếu'),
        ('VNDIS', 'VN Consumer Discretionary Index - Chỉ số hàng tiêu dùng xa xỉ'),
        ('VNHEAL', 'VN Healthcare Index - Chỉ số y tế'),
        ('VNTech', 'VN Technology Index - Chỉ số công nghệ'),
        ('VNSML', 'VN Small Cap Index - Chỉ số vốn hóa nhỏ'),
    ]

    for code, name in other_indices:
        indices_data.append({
            'index_code': code,
            'index_name': name,
            'num_stocks': 0,
            'tickers': 'Not available on TradingView'
        })

    # Create summary DataFrame
    summary_df = pd.DataFrame(indices_data)

    # Save summary
    summary_df.to_csv("hsx_indices/constituents/final_summary.csv", index=False, encoding='utf-8-sig')
    summary_df.to_json("hsx_indices/constituents/final_summary.json", orient='records', force_ascii=False, indent=2)

    print("\nFINAL SUMMARY:")
    print("-"*80)
    for _, row in summary_df.iterrows():
        status = "✓" if row['num_stocks'] > 0 else "✗"
        print(f"{status} {row['index_code']:<10} {row['num_stocks']:>3} stocks - {row['index_name']}")

    total_stocks = summary_df['num_stocks'].sum()
    available_indices = summary_df[summary_df['num_stocks'] > 0]['num_stocks'].count()

    print("\n" + "="*80)
    print(f"Total: {available_indices}/14 indices with constituent data")
    print(f"Total stocks: {total_stocks}")
    print("="*80)

if __name__ == "__main__":
    main()
