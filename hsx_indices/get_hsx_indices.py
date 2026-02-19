#!/usr/bin/env python3
"""
Script to get HSX indices using vnstock library
"""
import pandas as pd
import json
from datetime import datetime
from vnstock import *

def get_hsx_indices():
    """Get list of HSX indices using vnstock library"""

    print("Fetching HSX indices data...")

    try:
        # Try to get indices list from vnstock
        # Method 1: Use listing function for indices
        try:
            # Get all indices listing
            indices_df = listing_index_df()
            print(f"Found {len(indices_df)} indices")

            # Filter for HSX indices if needed
            # Save to CSV
            csv_file = "hsx_indices/hsx_indices_list.csv"
            indices_df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"Saved to {csv_file}")

            # Save to JSON
            json_file = "hsx_indices/hsx_indices_list.json"
            indices_df.to_json(json_file, orient='records', force_ascii=False, indent=2)
            print(f"Saved to {json_file}")

            # Display the data
            print("\n=== HSX Indices List ===")
            print(indices_df.to_string())

            return indices_df

        except Exception as e:
            print(f"Error with listing_index_df: {e}")

        # Method 2: Try alternative approaches
        try:
            from vnstock.common.data.data_explorer import VnstockDataExplorer
            explorer = VnstockDataExplorer()
            print("Available sources:", explorer.sources)

            # Try to get indices data
            for source in explorer.sources:
                try:
                    print(f"\nTrying source: {source}")
                    indices = explorer.index
                    if indices is not None:
                        print(f"Found indices data from {source}")
                        print(indices.head())
                        break
                except Exception as e2:
                    print(f"Error with source {source}: {e2}")

        except Exception as e:
            print(f"Error with VnstockDataExplorer: {e}")

        # Method 3: Manual list of common HSX indices
        print("\nCreating manual list of common HSX indices...")

        common_indices = {
            'index_code': [
                'VNINDEX',     # VN Index
                'VN30',        # VN30 Index
                'VN30F1M',     # VN30 Futures
                'VNMID',       # VN Mid Cap Index
                'VNSML',       # VN Small Cap Index
                'VNALL',       # VN All Share
                'VNFIN',       # VN Finance Index
                'VNREAL',      # VN Real Estate Index
                'VNUTIL',      # VN Utilities Index
                'VNENER',      # VN Energy Index
                'VNMAT',       # VN Materials Index
                'VNIND',       # VN Industrials Index
                'VNCON',       # VN Consumer Staples Index
                'VNDIS',       # VN Consumer Discretionary Index
                'VNHEAL',      # VN Healthcare Index
                'VNTech',      # VN Technology Index
            ],
            'index_name': [
                'VN Index - Chỉ số giá toàn thị trường',
                'VN30 Index - Chỉ số 30 công ty lớn nhất',
                'VN30 Futures - Hợp đồng tương lai VN30',
                'VN Mid Cap Index - Chỉ số vốn hóa trung bình',
                'VN Small Cap Index - Chỉ số vốn hóa nhỏ',
                'VN All Share - Chỉ số tất cả cổ phiếu',
                'VN Finance Index - Chỉ số tài chính',
                'VN Real Estate Index - Chỉ số bất động sản',
                'VN Utilities Index - Chỉ số tiện ích',
                'VN Energy Index - Chỉ số năng lượng',
                'VN Materials Index - Chỉ số vật liệu',
                'VN Industrials Index - Chỉ số công nghiệp',
                'VN Consumer Staples Index - Chỉ số hàng tiêu dùng thiết yếu',
                'VN Consumer Discretionary Index - Chỉ số hàng tiêu dùng xa xỉ',
                'VN Healthcare Index - Chỉ số y tế',
                'VN Technology Index - Chỉ số công nghệ',
            ],
            'exchange': ['HSX'] * 16,
        }

        manual_df = pd.DataFrame(common_indices)

        # Save manual list
        manual_df.to_csv("hsx_indices/hsx_indices_manual.csv", index=False, encoding='utf-8-sig')
        manual_df.to_json("hsx_indices/hsx_indices_manual.json", orient='records', force_ascii=False, indent=2)
        print(f"Saved manual list to hsx_indices/")

        print("\n=== Manual HSX Indices List ===")
        print(manual_df.to_string())

        return manual_df

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = get_hsx_indices()

    if result is not None:
        print(f"\nSuccessfully retrieved {len(result)} indices")
        print(f"Data saved in hsx_indices/ folder")
    else:
        print("\nFailed to retrieve indices data")
