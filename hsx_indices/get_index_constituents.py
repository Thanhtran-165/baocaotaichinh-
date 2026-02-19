#!/usr/bin/env python3
"""
Script to get constituent stocks of each HSX index using vnstock library
"""
import pandas as pd
import json
from datetime import datetime
from vnstock import *

def get_index_constituents(index_code):
    """Get constituent stocks for a specific index"""

    print(f"\nFetching constituents for {index_code}...")

    try:
        # Use vnstock to get index composition
        # Try different methods available in vnstock

        # Method 1: Use index_composition function
        try:
            df = index_composition(index_code)
            if df is not None and len(df) > 0:
                print(f"  Found {len(df)} stocks in {index_code}")
                return df
        except Exception as e:
            print(f"  Error with index_composition: {e}")

        # Method 2: Try using stock listing function
        try:
            # Some indices might be accessible through different functions
            from vnstock import stock_composition
            df = stock_composition(index_code)
            if df is not None and len(df) > 0:
                print(f"  Found {len(df)} stocks using stock_composition")
                return df
        except Exception as e:
            print(f"  Error with stock_composition: {e}")

        # Method 3: Try direct API call
        try:
            # Using the explorer
            from vnstock import Vnstock
            stock = Vnstock().stock(symbol=index_code, source='VCI')
            df = stock.index_composition
            if df is not None and len(df) > 0:
                print(f"  Found {len(df)} stocks using Vnstock explorer")
                return df
        except Exception as e:
            print(f"  Error with Vnstock explorer: {e}")

        print(f"  No constituents found for {index_code}")
        return None

    except Exception as e:
        print(f"  Error: {e}")
        return None


def main():
    """Main function to get all index constituents"""

    # Load the index list
    with open("hsx_indices/hsx_indices_manual.json", "r", encoding="utf-8") as f:
        indices = json.load(f)

    print(f"Found {len(indices)} indices to process")

    results = {}
    summary_data = []

    for idx_obj in indices:
        index_code = idx_obj['index_code']
        index_name = idx_obj['index_name']

        print(f"\n{'='*60}")
        print(f"Processing: {index_code} - {index_name}")
        print(f"{'='*60}")

        # Get constituents
        df = get_index_constituents(index_code)

        if df is not None:
            # Save individual index data
            csv_file = f"hsx_indices/constituents/{index_code}_constituents.csv"
            json_file = f"hsx_indices/constituents/{index_code}_constituents.json"

            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            df.to_json(json_file, orient='records', force_ascii=False, indent=2)

            print(f"  Saved to {csv_file}")
            print(f"  Saved to {json_file}")

            # Add to results
            results[index_code] = df.to_dict('records')
            summary_data.append({
                'index_code': index_code,
                'index_name': index_name,
                'num_stocks': len(df),
                'tickers': ', '.join(df.iloc[:, 0].tolist()[:10]) + ('...' if len(df) > 10 else '')
            })

            # Display the stock list
            print(f"\n  Constituents of {index_code}:")
            print(f"  {'Ticker':<10} {'Name':<50}")
            print(f"  {'-'*60}")
            for _, row in df.head(20).iterrows():
                ticker = row.iloc[0]
                name = row.iloc[1] if len(row) > 1 else ''
                print(f"  {ticker:<10} {name:<50}")
            if len(df) > 20:
                print(f"  ... and {len(df) - 20} more stocks")

        else:
            summary_data.append({
                'index_code': index_code,
                'index_name': index_name,
                'num_stocks': 0,
                'tickers': 'N/A'
            })

            # Create empty file for reference
            empty_data = [{'error': f'Could not fetch constituents for {index_code}'}]
            with open(f"hsx_indices/constituents/{index_code}_constituents.json", "w") as f:
                json.dump(empty_data, f, indent=2)

    # Save summary
    summary_df = pd.DataFrame(summary_data)
    summary_df.to_csv("hsx_indices/indices_summary.csv", index=False, encoding='utf-8-sig')
    summary_df.to_json("hsx_indices/indices_summary.json", orient='records', force_ascii=False, indent=2)

    # Save all results
    with open("hsx_indices/all_indices_constituents.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(summary_df.to_string())

    print(f"\n\nAll data saved in hsx_indices/constituents/ folder")


if __name__ == "__main__":
    # Create constituents folder
    import os
    os.makedirs("hsx_indices/constituents", exist_ok=True)

    main()
