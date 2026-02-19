"""
Test script for Reconciliation System

Tests the reconciliation module with FPT data to verify:
1. Metrics are computed correctly from raw statements
2. Discrepancies are detected accurately
3. Status codes are assigned appropriately
"""

import sys
from pathlib import Path

# Add webapp to path
sys.path.insert(0, str(Path(__file__).parent / "webapp"))

from analysis.reconciliation import reconcile_metric, reconcile_all_metrics
from stock_database.paths import default_db_path


def test_single_metric_reconciliation():
    """Test reconciliation of a single metric."""
    print("=" * 80)
    print("TEST 1: Single Metric Reconciliation - FPT ROE 2024")
    print("=" * 80)

    db_path = default_db_path()
    if not db_path.exists():
        print(f"❌ Database not found: {db_path}")
        return

    result = reconcile_metric("FPT", 2024, "roe", db_path)

    print(f"\nSymbol: {result['symbol']}")
    print(f"Year: {result['year']}")
    print(f"Metric: {result['metric']}")
    print(f"\nComputed: {result['computed']}")
    print(f"Provided: {result['provided']}")
    print(f"Delta Absolute: {result['delta_abs']}")
    print(f"Delta %: {result['delta_pct']}%")
    print(f"Status: {result['status']}")
    print(f"Tolerance: {result['tolerance_pct']}%")
    print(f"\nFormula: {result['formula']}")
    print(f"Inputs Used: {', '.join(result['inputs_used'])}")

    # Verify computation
    if result['computed'] is not None:
        expected_roe = 11225523196191.0 / 43751466292590.0  # Net income / Equity
        print(f"\n✓ Verification:")
        print(f"  Expected ROE: {expected_roe:.6f}")
        print(f"  Computed ROE: {result['computed']:.6f}")
        print(f"  Match: {abs(expected_roe - result['computed']) < 0.0001}")

    return result


def test_multiple_metrics_reconciliation():
    """Test reconciliation of multiple metrics."""
    print("\n" + "=" * 80)
    print("TEST 2: Multiple Metrics Reconciliation - FPT 2024")
    print("=" * 80)

    db_path = default_db_path()
    if not db_path.exists():
        print(f"❌ Database not found: {db_path}")
        return

    metrics_to_test = [
        "roe", "roa", "net_profit_margin", "gross_margin",
        "current_ratio", "debt_to_equity", "asset_turnover"
    ]

    result = reconcile_all_metrics("FPT", 2024, db_path, metrics_to_test)

    print(f"\nSymbol: {result['symbol']}")
    print(f"Year: {result['year']}")
    print(f"\nSummary:")
    for status, count in result['summary'].items():
        if count > 0:
            print(f"  {status.upper()}: {count}")

    print(f"\nDetailed Results:")
    print("-" * 80)

    for metric_result in result['metrics']:
        status_icon = {
            "OK": "✓",
            "WARN": "⚠",
            "FAIL": "❌",
            "MISSING_INPUT": "⊘",
            "NOT_APPLICABLE": "N/A"
        }.get(metric_result['status'], "?")

        print(f"\n{status_icon} {metric_result['metric'].upper()}")
        print(f"   Status: {metric_result['status']}")
        if metric_result['computed'] is not None:
            print(f"   Computed: {metric_result['computed']:.6f}")
            print(f"   Provided: {metric_result['provided']:.6f}")
            if metric_result['delta_pct'] is not None:
                print(f"   Delta: {metric_result['delta_pct']:.2f}%")
        else:
            print(f"   Computed: None (reason: {metric_result['status']})")
        print(f"   Formula: {metric_result['formula']}")

    return result


def test_discrepancy_detection():
    """Test detection of discrepancies."""
    print("\n" + "=" * 80)
    print("TEST 3: Discrepancy Detection")
    print("=" * 80)

    db_path = default_db_path()
    result = reconcile_all_metrics("FPT", 2024, db_path)

    # Count discrepancies
    ok_count = result['summary']['ok']
    warn_count = result['summary']['warn']
    fail_count = result['summary']['fail']

    print(f"\nDiscrepancy Summary:")
    print(f"  ✓ OK (within tolerance): {ok_count}")
    print(f"  ⚠ WARN (tolerance to 2x): {warn_count}")
    print(f"  ❌ FAIL (>2x tolerance): {fail_count}")

    # Show warnings and failures
    print(f"\nItems requiring attention:")
    for metric_result in result['metrics']:
        if metric_result['status'] in ['WARN', 'FAIL']:
            print(f"\n  {metric_result['status']}: {metric_result['metric']}")
            print(f"    Delta: {metric_result['delta_pct']:.2f}%")
            print(f"    Tolerance: {metric_result['tolerance_pct']}%")
            print(f"    Computed: {metric_result['computed']:.6f}")
            print(f"    Provided: {metric_result['provided']:.6f}")


def test_different_years():
    """Test reconciliation across multiple years."""
    print("\n" + "=" * 80)
    print("TEST 4: Multi-Year Comparison - FPT")
    print("=" * 80)

    db_path = default_db_path()
    years = [2023, 2024, 2025]

    for year in years:
        print(f"\n--- Year {year} ---")
        try:
            result = reconcile_metric("FPT", year, "roe", db_path)
            if result['computed'] is not None:
                print(f"  ROE: {result['computed']:.4f} | Provided: {result['provided']:.4f} | {result['status']}")
            else:
                print(f"  ROE: {result['status']}")
        except Exception as e:
            print(f"  Error: {e}")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("RECONCILIATION SYSTEM TEST SUITE")
    print("=" * 80)

    try:
        # Test 1: Single metric
        test_single_metric_reconciliation()

        # Test 2: Multiple metrics
        test_multiple_metrics_reconciliation()

        # Test 3: Discrepancy detection
        test_discrepancy_detection()

        # Test 4: Multi-year comparison
        test_different_years()

        print("\n" + "=" * 80)
        print("✓ ALL TESTS COMPLETED")
        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
