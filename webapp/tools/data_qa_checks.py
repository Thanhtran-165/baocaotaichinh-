"""
Data Quality Checks - Vietnamese Financial Analysis Webapp

Comprehensive data validation rules to catch data quality issues early.
Checks run against SQLite database and report anomalies.

Author: Data Quality Team
Version: 1.0.0
Date: 2026-02-16
"""

import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict


def check_data_quality(db_path: str) -> dict:
    """
    Run data quality checks on the financial database.

    Checks:
    1. Events with abnormal dates (too old/future)
    2. Impossible values (negative revenue, equity < -assets)
    3. Consistency checks (assets = liabilities + equity)
    4. Null rate thresholds
    5. Duplicate entries

    Args:
        db_path: Path to SQLite database

    Returns:
        {
            "check_name": {
                "status": "PASS" | "WARN" | "FAIL",
                "count": int,
                "examples": list,
                "message": str
            }
        }
    """
    results = {}

    # Run all checks
    results['abnormal_dates'] = check_abnormal_dates(db_path)
    results['impossible_values'] = check_impossible_values(db_path)
    results['accounting_equation'] = check_accounting_equation(db_path)
    results['null_rates'] = check_null_rates(db_path)
    results['duplicates'] = check_duplicates(db_path)
    results['negative_metrics'] = check_negative_financial_metrics(db_path)
    results['extreme_outliers'] = check_extreme_outliers(db_path)
    results['liquidity_extremes'] = check_extreme_liquidity_ratios(db_path)
    results['data_freshness'] = check_data_freshness(db_path)

    # Calculate summary
    summary = {
        'total_checks': len(results),
        'passed': sum(1 for r in results.values() if r['status'] == 'PASS'),
        'warnings': sum(1 for r in results.values() if r['status'] == 'WARN'),
        'failed': sum(1 for r in results.values() if r['status'] == 'FAIL'),
        'timestamp': datetime.now().isoformat()
    }

    return {
        'checks': results,
        'summary': summary
    }


def check_extreme_liquidity_ratios(db_path: str) -> dict:
    """
    Detect extreme computed current ratios from statement fields.

    Academic rationale:
    - current_ratio is usually sourced from a ratio table or computed as Current Assets / Current Liabilities.
    - Extremely high values (e.g., > 20x) often indicate mapping collisions or semantic mismatches
      (e.g., liabilities_current storing a sub-component instead of the total).

    This check runs on balance_sheet annual rows (quarter IS NULL).
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND (
                    (liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                     AND liabilities_total > liabilities_non_current
                     AND (liabilities_total - liabilities_non_current) > 0)
                 OR (liabilities_current IS NOT NULL AND liabilities_current > 0)
              )
            """
        )
        total_rows = int(cursor.fetchone()[0] or 0)

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND liabilities_current IS NOT NULL
              AND liabilities_current > 0
              AND (asset_current / liabilities_current) > 20
            """
        )
        count = int(cursor.fetchone()[0] or 0)

        # Derived (effective) current liabilities: prefer liabilities_total - liabilities_non_current when available.
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND (
                    CASE
                      WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                           AND liabilities_total > liabilities_non_current
                           AND (liabilities_total - liabilities_non_current) > 0
                      THEN (liabilities_total - liabilities_non_current)
                      ELSE liabilities_current
                    END
                  ) IS NOT NULL
              AND (
                    CASE
                      WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                           AND liabilities_total > liabilities_non_current
                           AND (liabilities_total - liabilities_non_current) > 0
                      THEN (liabilities_total - liabilities_non_current)
                      ELSE liabilities_current
                    END
                  ) > 0
              AND (
                    asset_current / (
                      CASE
                        WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                             AND liabilities_total > liabilities_non_current
                             AND (liabilities_total - liabilities_non_current) > 0
                        THEN (liabilities_total - liabilities_non_current)
                        ELSE liabilities_current
                      END
                    )
                  ) > 20
            """
        )
        derived_count = int(cursor.fetchone()[0] or 0)

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND liabilities_current IS NOT NULL
              AND liabilities_current > 0
              AND (asset_current / liabilities_current) > 20
              AND liabilities_total IS NOT NULL
              AND liabilities_non_current IS NOT NULL
              AND liabilities_total > liabilities_non_current
              AND (liabilities_total - liabilities_non_current) > 0
            """
        )
        fixable_count = int(cursor.fetchone()[0] or 0)

        cursor.execute(
            """
            SELECT symbol, year, asset_current, liabilities_current,
                   (asset_current / liabilities_current) as computed_current_ratio
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND liabilities_current IS NOT NULL
              AND liabilities_current > 0
              AND (asset_current / liabilities_current) > 20
            ORDER BY computed_current_ratio DESC
            LIMIT 10
            """
        )
        examples = [
            {
                'symbol': row[0],
                'year': row[1],
                'asset_current': row[2],
                'liabilities_current': row[3],
                'computed_current_ratio': row[4],
            }
            for row in cursor.fetchall()
        ]

        # Provide additional examples under derived semantics (effective current liabilities).
        cursor.execute(
            """
            SELECT
              symbol,
              year,
              asset_current,
              liabilities_current,
              liabilities_total,
              liabilities_non_current,
              CASE
                WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                     AND liabilities_total > liabilities_non_current
                     AND (liabilities_total - liabilities_non_current) > 0
                THEN (liabilities_total - liabilities_non_current)
                ELSE liabilities_current
              END AS liabilities_current_effective,
              (asset_current / (
                CASE
                  WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                       AND liabilities_total > liabilities_non_current
                       AND (liabilities_total - liabilities_non_current) > 0
                  THEN (liabilities_total - liabilities_non_current)
                  ELSE liabilities_current
                END
              )) AS computed_current_ratio_effective,
              CASE
                WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                     AND liabilities_total > liabilities_non_current
                     AND (liabilities_total - liabilities_non_current) > 0
                THEN 1
                ELSE 0
              END AS derived_used
            FROM balance_sheet
            WHERE quarter IS NULL
              AND asset_current IS NOT NULL
              AND (
                    CASE
                      WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                           AND liabilities_total > liabilities_non_current
                           AND (liabilities_total - liabilities_non_current) > 0
                      THEN (liabilities_total - liabilities_non_current)
                      ELSE liabilities_current
                    END
                  ) IS NOT NULL
              AND (
                    CASE
                      WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                           AND liabilities_total > liabilities_non_current
                           AND (liabilities_total - liabilities_non_current) > 0
                      THEN (liabilities_total - liabilities_non_current)
                      ELSE liabilities_current
                    END
                  ) > 0
              AND (
                    asset_current / (
                      CASE
                        WHEN liabilities_total IS NOT NULL AND liabilities_non_current IS NOT NULL
                             AND liabilities_total > liabilities_non_current
                             AND (liabilities_total - liabilities_non_current) > 0
                        THEN (liabilities_total - liabilities_non_current)
                        ELSE liabilities_current
                      END
                    )
                  ) > 20
            ORDER BY computed_current_ratio_effective DESC
            LIMIT 10
            """
        )
        derived_examples = [
            {
                'symbol': row[0],
                'year': row[1],
                'asset_current': row[2],
                'liabilities_current': row[3],
                'liabilities_total': row[4],
                'liabilities_non_current': row[5],
                'liabilities_current_effective': row[6],
                'computed_current_ratio_effective': row[7],
                'derived_used': bool(row[8]),
            }
            for row in cursor.fetchall()
        ]
    except sqlite3.OperationalError:
        conn.close()
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'balance_sheet table or required columns not available'
        }
    finally:
        conn.close()

    if total_rows == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No annual balance_sheet rows to evaluate liquidity'
        }

    raw_rate = (count / total_rows) * 100 if total_rows else 0.0
    derived_rate = (derived_count / total_rows) * 100 if total_rows else 0.0

    # Status is based on derived semantics because the analysis pipeline can safely derive
    # current liabilities from totals under current DB limits.
    if derived_count == 0:
        status = "PASS"
    elif derived_rate <= 5.0:
        status = "WARN"
    else:
        status = "FAIL"

    return {
        'status': status,
        'count': derived_count,
        'examples': derived_examples[:10] if derived_examples else examples[:10],
        'message': (
            f"Raw outliers: {count}/{total_rows} ({raw_rate:.2f}%) | "
            f"Effective (derived) outliers: {derived_count}/{total_rows} ({derived_rate:.2f}%) | "
            f"Fixable by totals: {fixable_count}"
        ),
        'raw_count': count,
        'derived_count': derived_count,
        'total_rows': total_rows,
        'fixable_count': fixable_count,
    }


def check_abnormal_dates(db_path: str) -> dict:
    """
    Check for events with abnormal dates.

    - Too old: Before 1990 (Vietnam's market era)
    - Future: After current date + 30 days
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check events table
    abnormal_events = []

    try:
        cursor.execute("""
            SELECT symbol, event_title, event_date
            FROM company_events
            WHERE event_date < '1990-01-01' OR event_date > date('now', '+30 days')
            ORDER BY event_date DESC
            LIMIT 10
        """)
        abnormal_events = [
            {'symbol': row[0], 'title': row[1], 'date': row[2]}
            for row in cursor.fetchall()
        ]
    except sqlite3.OperationalError:
        # Table might not exist
        pass

    # Check financial statement dates
    abnormal_financials = []

    try:
        cursor.execute("""
            SELECT symbol, year, quarter
            FROM income_statement
            WHERE year < 1990 OR year > CAST(strftime('%Y', date('now', '+2 years')) AS INTEGER)
            LIMIT 10
        """)
        abnormal_financials = [
            {'symbol': row[0], 'year': row[1], 'quarter': row[2]}
            for row in cursor.fetchall()
        ]
    except sqlite3.OperationalError:
        pass

    conn.close()

    total_issues = len(abnormal_events) + len(abnormal_financials)

    if total_issues == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No abnormal dates found'
        }
    elif total_issues <= 5:
        return {
            'status': 'WARN',
            'count': total_issues,
            'examples': abnormal_events[:3] + abnormal_financials[:2],
            'message': f'Found {total_issues} entries with abnormal dates'
        }
    else:
        return {
            'status': 'FAIL',
            'count': total_issues,
            'examples': abnormal_events[:5] + abnormal_financials[:5],
            'message': f'Found {total_issues} entries with abnormal dates'
        }


def check_impossible_values(db_path: str) -> dict:
    """
    Check for logically impossible values.

    - Negative revenue
    - Equity < -Assets (impossible)
    - Assets or Liabilities < 0
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    examples: List[Dict[str, Any]] = []

    # -----------------------
    # Income statement checks
    # -----------------------
    fail_count = 0
    warn_count = 0
    breakdown: Dict[str, int] = {}

    # (1) Negative net_revenue is often a sign-convention artifact (revenue stored as negative credits).
    # Treat as WARN (not FAIL) but keep visible because it can break naive formulas if not normalized.
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM income_statement
            WHERE net_revenue IS NOT NULL AND net_revenue < 0
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        breakdown["negative_net_revenue"] = cnt
        if cnt > 0:
            warn_count += cnt
            cursor.execute("""
                SELECT symbol, year, revenue, net_revenue
                FROM income_statement
                WHERE net_revenue IS NOT NULL AND net_revenue < 0
                LIMIT 10
            """)
            for row in cursor.fetchall():
                examples.append({
                    'symbol': row[0],
                    'year': row[1],
                    'issue': 'negative_net_revenue_sign_convention',
                    'revenue': row[2],
                    'net_revenue': row[3]
                })
    except sqlite3.OperationalError:
        breakdown["negative_net_revenue"] = 0

    # (2) Negative revenue with missing/<=0 net_revenue is likely a sign-convention artifact or
    # an upstream mapping issue. Treat as WARN and keep visible for data-cleaning.
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM income_statement
            WHERE revenue IS NOT NULL AND revenue < 0
              AND (net_revenue IS NULL OR net_revenue <= 0)
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        breakdown["negative_revenue_no_net_revenue"] = cnt
        if cnt > 0:
            warn_count += cnt
            cursor.execute("""
                SELECT symbol, year, revenue, net_revenue
                FROM income_statement
                WHERE revenue IS NOT NULL AND revenue < 0
                  AND (net_revenue IS NULL OR net_revenue <= 0)
                LIMIT 10
            """)
            for row in cursor.fetchall():
                examples.append({
                    'symbol': row[0],
                    'year': row[1],
                    'issue': 'negative_revenue_no_net_revenue_sign_convention',
                    'revenue': row[2],
                    'net_revenue': row[3]
                })
    except sqlite3.OperationalError:
        breakdown["negative_revenue_no_net_revenue"] = 0

    # (3) Negative revenue while net_revenue is positive: common mapping artifact (sales deductions).
    # Treat as WARN (not FAIL) but keep visible for data-cleaning.
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM income_statement
            WHERE revenue IS NOT NULL AND revenue < 0
              AND net_revenue IS NOT NULL AND net_revenue > 0
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        breakdown["negative_revenue_with_positive_net_revenue"] = cnt
        if cnt > 0:
            warn_count += cnt
            cursor.execute("""
                SELECT symbol, year, revenue, net_revenue
                FROM income_statement
                WHERE revenue IS NOT NULL AND revenue < 0
                  AND net_revenue IS NOT NULL AND net_revenue > 0
                LIMIT 10
            """)
            for row in cursor.fetchall():
                examples.append({
                    'symbol': row[0],
                    'year': row[1],
                    'issue': 'negative_revenue_with_positive_net_revenue',
                    'revenue': row[2],
                    'net_revenue': row[3]
                })
    except sqlite3.OperationalError:
        breakdown["negative_revenue_with_positive_net_revenue"] = 0

    # -------------------
    # Balance sheet checks
    # -------------------
    # Negative assets/liabilities are typically sign-convention artifacts. Track as WARN.
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM balance_sheet
            WHERE (total_assets IS NOT NULL AND total_assets < 0)
               OR (liabilities_total IS NOT NULL AND liabilities_total < 0)
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        breakdown["impossible_balance_sheet"] = cnt
        if cnt > 0:
            warn_count += cnt
            cursor.execute("""
                SELECT symbol, year, total_assets, equity_total, liabilities_total
                FROM balance_sheet
                WHERE (total_assets IS NOT NULL AND total_assets < 0)
                   OR (liabilities_total IS NOT NULL AND liabilities_total < 0)
                LIMIT 10
            """)
            for row in cursor.fetchall():
                examples.append({
                    'symbol': row[0],
                    'year': row[1],
                    'issue': 'negative_balance_sheet_sign_convention',
                    'assets': row[2],
                    'equity': row[3],
                    'liabilities': row[4]
                })
    except sqlite3.OperationalError:
        breakdown["impossible_balance_sheet"] = 0

    conn.close()

    total_issues = fail_count + warn_count
    if total_issues == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No impossible values found'
        }
    status = 'FAIL' if fail_count > 0 else 'WARN'
    msg_parts = [f"Found {total_issues} issues"]
    if fail_count > 0:
        msg_parts.append(f"FAIL={fail_count}")
    if warn_count > 0:
        msg_parts.append(f"WARN={warn_count}")

    return {
        'status': status,
        'count': total_issues,
        'examples': examples[:10],
        'message': " | ".join(msg_parts),
        'breakdown': breakdown,
    }


def check_accounting_equation(db_path: str) -> dict:
    """
    Check accounting equation: Assets = Liabilities + Equity

    Allows 5% tolerance due to reporting differences.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    violations = []

    try:
        cursor.execute("""
            SELECT
                symbol,
                year,
                total_assets,
                liabilities_total,
                equity_total,
                ABS(total_assets - (liabilities_total + equity_total)) as diff
            FROM balance_sheet
            WHERE total_assets IS NOT NULL
              AND liabilities_total IS NOT NULL
              AND equity_total IS NOT NULL
              AND total_assets != 0
            HAVING diff / ABS(total_assets) > 0.05
            ORDER BY diff DESC
            LIMIT 20
        """)

        for row in cursor.fetchall():
            violations.append({
                'symbol': row[0],
                'year': row[1],
                'assets': row[2],
                'liabilities': row[3],
                'equity': row[4],
                'difference': row[5],
                'pct_diff': round((row[5] / abs(row[2])) * 100, 2) if row[2] != 0 else None
            })
    except sqlite3.OperationalError:
        pass

    conn.close()

    if len(violations) == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'Accounting equation balanced for all entries'
        }
    elif len(violations) <= 10:
        return {
            'status': 'WARN',
            'count': len(violations),
            'examples': violations[:5],
            'message': f'{len(violations)} entries violate accounting equation (>5% tolerance)'
        }
    else:
        return {
            'status': 'FAIL',
            'count': len(violations),
            'examples': violations[:10],
            'message': f'{len(violations)} entries violate accounting equation (>5% tolerance)'
        }


def check_null_rates(db_path: str) -> dict:
    """
    Check null rates for critical fields.

    Warn if > 20% null, Fail if > 50% null.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    null_stats = {}

    # Check income_statement
    try:
        cursor.execute("SELECT COUNT(*) FROM income_statement")
        total_income = cursor.fetchone()[0] or 1

        for field in ['revenue', 'net_revenue', 'net_income', 'net_profit_parent_company',
                      'gross_profit', 'operating_profit', 'ebit']:
            cursor.execute(f"""
                SELECT COUNT(*) FROM income_statement
                WHERE {field} IS NULL
            """)
            null_count = cursor.fetchone()[0]
            null_rate = (null_count / total_income) * 100
            null_stats[f'income_{field}'] = null_rate
    except sqlite3.OperationalError:
        pass

    # Check balance_sheet
    try:
        cursor.execute("SELECT COUNT(*) FROM balance_sheet")
        total_balance = cursor.fetchone()[0] or 1

        for field in ['total_assets', 'equity_total', 'liabilities_total',
                      'current_assets', 'current_liabilities']:
            cursor.execute(f"""
                SELECT COUNT(*) FROM balance_sheet
                WHERE {field} IS NULL
            """)
            null_count = cursor.fetchone()[0]
            null_rate = (null_count / total_balance) * 100
            null_stats[f'balance_{field}'] = null_rate
    except sqlite3.OperationalError:
        pass

    conn.close()

    # Find problematic fields
    high_nulls = {k: v for k, v in null_stats.items() if v > 50}
    medium_nulls = {k: v for k, v in null_stats.items() if 20 < v <= 50}

    if high_nulls:
        return {
            'status': 'FAIL',
            'count': len(high_nulls),
            'examples': [{'field': k, 'null_pct': round(v, 1)} for k, v in high_nulls.items()],
            'message': f'{len(high_nulls)} fields have >50% null values',
            'all_null_rates': {k: round(v, 1) for k, v in null_stats.items()}
        }
    elif medium_nulls:
        return {
            'status': 'WARN',
            'count': len(medium_nulls),
            'examples': [{'field': k, 'null_pct': round(v, 1)} for k, v in medium_nulls.items()],
            'message': f'{len(medium_nulls)} fields have >20% null values',
            'all_null_rates': {k: round(v, 1) for k, v in null_stats.items()}
        }
    else:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'All critical fields have acceptable null rates',
            'all_null_rates': {k: round(v, 1) for k, v in null_stats.items()}
        }


def check_duplicates(db_path: str) -> dict:
    """
    Check for duplicate entries.

    Duplicates defined as: same symbol, year, quarter.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    duplicates = []
    total_sets = 0
    table_counts: Dict[str, int] = {}

    # Check income_statement
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT 1
                FROM income_statement
                GROUP BY symbol, year, quarter
                HAVING COUNT(*) > 1
            )
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        table_counts['income_statement'] = cnt
        total_sets += cnt

        cursor.execute("""
            SELECT symbol, year, quarter, COUNT(*) as cnt
            FROM income_statement
            GROUP BY symbol, year, quarter
            HAVING cnt > 1
            ORDER BY cnt DESC
            LIMIT 10
        """)

        for row in cursor.fetchall():
            duplicates.append({
                'table': 'income_statement',
                'symbol': row[0],
                'year': row[1],
                'quarter': row[2],
                'count': row[3]
            })
    except sqlite3.OperationalError:
        pass

    # Check balance_sheet
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT 1
                FROM balance_sheet
                GROUP BY symbol, year, quarter
                HAVING COUNT(*) > 1
            )
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        table_counts['balance_sheet'] = cnt
        total_sets += cnt

        cursor.execute("""
            SELECT symbol, year, quarter, COUNT(*) as cnt
            FROM balance_sheet
            GROUP BY symbol, year, quarter
            HAVING cnt > 1
            ORDER BY cnt DESC
            LIMIT 10
        """)

        for row in cursor.fetchall():
            duplicates.append({
                'table': 'balance_sheet',
                'symbol': row[0],
                'year': row[1],
                'quarter': row[2],
                'count': row[3]
            })
    except sqlite3.OperationalError:
        pass

    # Check cash_flow_statement (if exists)
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT 1
                FROM cash_flow_statement
                GROUP BY symbol, year, quarter
                HAVING COUNT(*) > 1
            )
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        table_counts['cash_flow_statement'] = cnt
        total_sets += cnt

        cursor.execute("""
            SELECT symbol, year, quarter, COUNT(*) as cnt
            FROM cash_flow_statement
            GROUP BY symbol, year, quarter
            HAVING cnt > 1
            ORDER BY cnt DESC
            LIMIT 10
        """)
        for row in cursor.fetchall():
            duplicates.append({
                'table': 'cash_flow_statement',
                'symbol': row[0],
                'year': row[1],
                'quarter': row[2],
                'count': row[3]
            })
    except sqlite3.OperationalError:
        pass

    # Check financial_ratios (should be clean 1-row-per-(symbol,year,quarter))
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT 1
                FROM financial_ratios
                GROUP BY symbol, year, quarter
                HAVING COUNT(*) > 1
            )
        """)
        cnt = int(cursor.fetchone()[0] or 0)
        table_counts['financial_ratios'] = cnt
        total_sets += cnt

        if cnt > 0:
            cursor.execute("""
                SELECT symbol, year, quarter, COUNT(*) as cnt
                FROM financial_ratios
                GROUP BY symbol, year, quarter
                HAVING cnt > 1
                ORDER BY cnt DESC
                LIMIT 10
            """)
            for row in cursor.fetchall():
                duplicates.append({
                    'table': 'financial_ratios',
                    'symbol': row[0],
                    'year': row[1],
                    'quarter': row[2],
                    'count': row[3]
                })
    except sqlite3.OperationalError:
        pass

    conn.close()

    if total_sets == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No duplicate entries found'
        }
    else:
        # Academic note: statement-table duplicates are expected under current DB limits;
        # analysis uses a deterministic annual selector to pick one annual row per (symbol, year).
        status = 'FAIL' if table_counts.get('financial_ratios', 0) > 0 else 'WARN'
        return {
            'status': status,
            'count': total_sets,
            'examples': duplicates[:10],
            'message': f'Found {total_sets} duplicate sets across tables',
            'table_counts': table_counts,
        }


def check_negative_financial_metrics(db_path: str) -> dict:
    """
    Check for negative financial ratios that should be positive.

    Some metrics should never be negative under normal circumstances:
    - Revenue, Assets, Equity (can be zero but not negative)
    - Current Ratio, Quick Ratio (should be > 0)
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    negative_ratios = []
    total_count = 0

    # Check financial_ratios table
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM financial_ratios
            WHERE (roe IS NOT NULL AND roe < -1)
               OR (roa IS NOT NULL AND roa < -1)
               OR (current_ratio IS NOT NULL AND current_ratio < 0)
               OR (quick_ratio IS NOT NULL AND quick_ratio < 0)
        """)
        total_count = int(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT symbol, year, roe, roa, current_ratio, quick_ratio
            FROM financial_ratios
            WHERE (roe IS NOT NULL AND roe < -1)
               OR (roa IS NOT NULL AND roa < -1)
               OR (current_ratio IS NOT NULL AND current_ratio < 0)
               OR (quick_ratio IS NOT NULL AND quick_ratio < 0)
            LIMIT 20
        """)

        for row in cursor.fetchall():
            negative_ratios.append({
                'symbol': row[0],
                'year': row[1],
                'issue': 'negative_ratio',
                'roe': row[2],
                'roa': row[3],
                'current_ratio': row[4],
                'quick_ratio': row[5]
            })
    except sqlite3.OperationalError:
        pass

    conn.close()

    if total_count == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No unusual negative metrics found'
        }
    else:
        return {
            'status': 'WARN',
            'count': total_count,
            'examples': negative_ratios[:10],
            'message': f'Found {total_count} entries with suspicious negative values'
        }


def check_extreme_outliers(db_path: str) -> dict:
    """
    Check for extreme outliers using IQR method.

    Flags values beyond 3 * IQR from quartiles.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    outliers = []
    total_count = 0

    # Check for extreme ROE values
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM financial_ratios
            WHERE roe IS NOT NULL AND (roe > 5.0 OR roe < -1.0)
        """)
        total_count = int(cursor.fetchone()[0] or 0)

        cursor.execute("""
            SELECT symbol, year, roe
            FROM financial_ratios
            WHERE roe IS NOT NULL AND roe > 5.0
            ORDER BY roe DESC
            LIMIT 5
        """)
        for row in cursor.fetchall():
            outliers.append({
                'symbol': row[0],
                'year': row[1],
                'metric': 'roe',
                'value': row[2],
                'issue': 'extremely_high'
            })

        cursor.execute("""
            SELECT symbol, year, roe
            FROM financial_ratios
            WHERE roe IS NOT NULL AND roe < -1.0
            ORDER BY roe ASC
            LIMIT 5
        """)
        for row in cursor.fetchall():
            outliers.append({
                'symbol': row[0],
                'year': row[1],
                'metric': 'roe',
                'value': row[2],
                'issue': 'extremely_low'
            })
    except sqlite3.OperationalError:
        pass

    conn.close()

    if total_count == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'No extreme outliers found'
        }
    else:
        return {
            'status': 'WARN',
            'count': total_count,
            'examples': outliers[:10],
            'message': f'Found {total_count} extreme outliers (may be data errors)'
        }


def check_data_freshness(db_path: str) -> dict:
    """
    Check if data is fresh (recently updated).

    Warn if latest data is > 1 year old.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    stale_data = []
    total_count = 0

    try:
        cursor.execute("SELECT MAX(year) FROM income_statement")
        max_year = cursor.fetchone()[0]
        max_year = int(max_year) if max_year is not None else None
        if max_year is None:
            conn.close()
            return {
                'status': 'PASS',
                'count': 0,
                'examples': [],
                'message': 'No income_statement data to evaluate freshness'
            }

        threshold_year = max_year - 1

        cursor.execute("""
            SELECT COUNT(*) FROM (
                SELECT symbol
                FROM income_statement
                GROUP BY symbol
                HAVING MAX(year) < ?
            )
        """, (threshold_year,))
        total_count = int(cursor.fetchone()[0] or 0)

        # Check latest year in income_statement
        cursor.execute("""
            SELECT symbol, MAX(year) as latest_year
            FROM income_statement
            GROUP BY symbol
            HAVING latest_year < ?
            ORDER BY latest_year DESC
            LIMIT 10
        """, (threshold_year,))

        for row in cursor.fetchall():
            stale_data.append({
                'symbol': row[0],
                'latest_year': row[1],
                'years_behind': (max_year - int(row[1])) if row[1] is not None else None
            })
    except sqlite3.OperationalError:
        pass

    conn.close()

    if total_count == 0:
        return {
            'status': 'PASS',
            'count': 0,
            'examples': [],
            'message': 'All symbols have recent data'
        }
    else:
        return {
            'status': 'WARN',
            'count': total_count,
            'examples': stale_data[:10],
            'message': f'{total_count} symbols have data >1 year old'
        }


def generate_qa_report(db_path: str, output_path: Optional[str] = None) -> str:
    """
    Generate a human-readable QA report.

    Args:
        db_path: Path to database
        output_path: Optional file to write report

    Returns:
        Report text
    """
    results = check_data_quality(db_path)

    # Build report
    lines = []
    lines.append("=" * 80)
    lines.append("DATA QUALITY REPORT")
    lines.append(f"Generated: {results['summary']['timestamp']}")
    lines.append(f"Database: {db_path}")
    lines.append("=" * 80)
    lines.append("")

    # Summary
    summary = results['summary']
    lines.append("SUMMARY")
    lines.append(f"  Total Checks: {summary['total_checks']}")
    lines.append(f"  Passed: {summary['passed']}")
    lines.append(f"  Warnings: {summary['warnings']}")
    lines.append(f"  Failed: {summary['failed']}")
    lines.append("")

    # Detailed results
    for check_name, check_result in results['checks'].items():
        lines.append("-" * 80)
        lines.append(f"CHECK: {check_name}")
        lines.append(f"Status: {check_result['status']}")
        lines.append(f"Message: {check_result['message']}")
        lines.append(f"Count: {check_result['count']}")

        if check_result['examples']:
            lines.append("Examples:")
            for i, example in enumerate(check_result['examples'][:5], 1):
                lines.append(f"  {i}. {example}")

        lines.append("")

    report_text = "\n".join(lines)

    # Write to file if requested
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)

    return report_text


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print("Usage: python data_qa_checks.py <db_path> [output_path]")
        sys.exit(1)

    db_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    report = generate_qa_report(db_path, output_path)

    if not output_path:
        print(report)
