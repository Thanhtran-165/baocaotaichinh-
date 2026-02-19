#!/usr/bin/env python3
"""
Data Coverage Scanner for Vietnamese Financial Analysis Webapp

This script scans the SQLite database and generates coverage reports for:
- balance_sheet
- income_statement
- cash_flow_statement
- financial_ratios
- stock_price_history
- stock_industry

Outputs:
- webapp/analysis/reports/data_coverage_report.md (human readable)
- webapp/analysis/reports/data_coverage_report.csv (machine readable)
"""

import sqlite3
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Any
from collections import defaultdict


def get_db_path() -> Path:
    """Get the database path from stock_database/paths.py"""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent / "stock_database"))
    from paths import default_db_path
    return default_db_path()


def get_table_columns(conn: sqlite3.Connection, table_name: str) -> List[Dict[str, Any]]:
    """Get column information for a table using PRAGMA"""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = []
    for row in cursor.fetchall():
        columns.append({
            'cid': row[0],
            'name': row[1],
            'type': row[2],
            'notnull': row[3],
            'default_value': row[4],
            'pk': row[5]
        })
    return columns


def calculate_null_rate(conn: sqlite3.Connection, table_name: str, column_name: str) -> float:
    """Calculate the null rate for a column"""
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT
            CAST(COUNT(*) AS REAL) as total_rows,
            CAST(SUM(CASE WHEN {column_name} IS NULL THEN 1 ELSE 0 END) AS REAL) as null_rows
        FROM {table_name}
    """)
    total_rows, null_rows = cursor.fetchone()
    if total_rows == 0:
        return 0.0
    return (null_rows / total_rows) * 100


def get_year_range(conn: sqlite3.Connection, table_name: str) -> Tuple[int, int]:
    """Get min and max year from a table if it has a year column"""
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT MIN(year), MAX(year) FROM {table_name} WHERE year IS NOT NULL")
        result = cursor.fetchone()
        if result and result[0] is not None:
            return result[0], result[1]
        return None, None
    except sqlite3.OperationalError:
        # Table doesn't have a year column
        return None, None


def get_row_count(conn: sqlite3.Connection, table_name: str) -> int:
    """Get total row count for a table"""
    cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    return cursor.fetchone()[0]


def analyze_table(conn: sqlite3.Connection, table_name: str) -> List[Dict[str, Any]]:
    """Analyze a single table and return coverage statistics"""
    print(f"  Analyzing table: {table_name}")

    columns = get_table_columns(conn, table_name)
    row_count = get_row_count(conn, table_name)
    min_year, max_year = get_year_range(conn, table_name)

    results = []
    for col in columns:
        col_name = col['name']

        # Skip metadata columns from null analysis
        if col_name in ['id', 'created_at', 'updated_at', 'data_json']:
            continue

        null_rate = calculate_null_rate(conn, table_name, col_name)

        # Determine years covered
        if min_year and max_year:
            years_covered = f"{min_year}-{max_year}"
        else:
            years_covered = "N/A"

        results.append({
            'table': table_name,
            'column': col_name,
            'null_rate': round(null_rate, 2),
            'years_covered': years_covered,
            'row_count': row_count,
            'notes': ''
        })

    return results


def analyze_stock_price_history(conn: sqlite3.Connection) -> Dict[str, int]:
    """Count rows per symbol in stock_price_history"""
    print("  Analyzing stock_price_history per symbol")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT symbol, COUNT(*) as row_count
        FROM stock_price_history
        GROUP BY symbol
        ORDER BY row_count DESC
    """)
    return {row[0]: row[1] for row in cursor.fetchall()}


def analyze_stock_industry(conn: sqlite3.Connection) -> Dict[str, Dict[str, int]]:
    """Analyze stock_industry table: distribution by icb_name3 and stocks per industry"""
    print("  Analyzing stock_industry")

    cursor = conn.cursor()

    # Get distribution of icb_name3 values
    cursor.execute("""
        SELECT icb_name3, COUNT(*) as count
        FROM stock_industry
        WHERE icb_name3 IS NOT NULL
        GROUP BY icb_name3
        ORDER BY count DESC
    """)
    industry_distribution = {row[0]: row[1] for row in cursor.fetchall()}

    # Get stocks per industry
    cursor.execute("""
        SELECT icb_name3, COUNT(*) as count
        FROM stock_industry
        WHERE icb_name3 IS NOT NULL
        GROUP BY icb_name3
        ORDER BY count DESC
    """)
    stocks_per_industry = {row[0]: row[1] for row in cursor.fetchall()}

    return {
        'industry_distribution': industry_distribution,
        'stocks_per_industry': stocks_per_industry
    }


def generate_markdown_report(
    all_results: List[Dict[str, Any]],
    stock_price_counts: Dict[str, int],
    industry_analysis: Dict[str, Dict[str, int]],
    output_path: Path
):
    """Generate human-readable markdown report"""
    print(f"Generating markdown report: {output_path}")

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Data Coverage Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")

        # Summary section
        f.write("## Executive Summary\n\n")
        f.write("This report provides a comprehensive overview of data coverage across the ")
        f.write("Vietnamese financial database. It includes null rate analysis, year coverage, ")
        f.write("and industry distributions.\n\n")

        # Table-by-table analysis
        f.write("## Table Coverage Analysis\n\n")

        # Group results by table
        tables = {}
        for result in all_results:
            table = result['table']
            if table not in tables:
                tables[table] = []
            tables[table].append(result)

        # Write each table's analysis
        for table_name, table_results in sorted(tables.items()):
            f.write(f"### {table_name}\n\n")

            if table_results:
                row_count = table_results[0]['row_count']
                years = table_results[0]['years_covered']
                f.write(f"- **Total Rows:** {row_count:,}\n")
                f.write(f"- **Years Covered:** {years}\n")
                f.write(f"- **Columns Analyzed:** {len(table_results)}\n\n")

                # Columns with high null rates
                high_null = [r for r in table_results if r['null_rate'] > 50]
                if high_null:
                    f.write(f"**⚠️ High Null Rate Columns (>50%):**\n\n")
                    for col in sorted(high_null, key=lambda x: x['null_rate'], reverse=True):
                        f.write(f"- `{col['column']}`: {col['null_rate']}% null\n")
                    f.write("\n")

                # Columns with good coverage
                good_coverage = [r for r in table_results if r['null_rate'] <= 10]
                if good_coverage:
                    f.write(f"**✅ Good Coverage Columns (≤10% null):**\n\n")
                    for col in sorted(good_coverage, key=lambda x: x['null_rate']):
                        f.write(f"- `{col['column']}`: {col['null_rate']}% null\n")
                    f.write("\n")

        # Stock Price History section
        f.write("## Stock Price History Details\n\n")
        f.write(f"**Total Symbols with Price Data:** {len(stock_price_counts):,}\n\n")

        # Top symbols by data points
        f.write("### Top 20 Symbols by Price Data Points\n\n")
        f.write("| Rank | Symbol | Data Points |\n")
        f.write("|------|--------|-------------|\n")
        for i, (symbol, count) in enumerate(list(stock_price_counts.items())[:20], 1):
            f.write(f"| {i} | {symbol} | {count:,} |\n")
        f.write("\n")

        # Bottom symbols
        if len(stock_price_counts) > 20:
            f.write("### Bottom 10 Symbols by Price Data Points\n\n")
            f.write("| Rank | Symbol | Data Points |\n")
            f.write("|------|--------|-------------|\n")
            for i, (symbol, count) in enumerate(list(stock_price_counts.items())[-10:], len(stock_price_counts) - 9):
                f.write(f"| {i} | {symbol} | {count:,} |\n")
            f.write("\n")

        # Industry Analysis section
        f.write("## Stock Industry Analysis\n\n")
        f.write(f"**Total Industries (ICB Level 3):** {len(industry_analysis['stocks_per_industry'])}\n\n")

        f.write("### Industries by Stock Count\n\n")
        f.write("| Rank | Industry | Stock Count |\n")
        f.write("|------|----------|-------------|\n")
        for i, (industry, count) in enumerate(
            sorted(industry_analysis['stocks_per_industry'].items(), key=lambda x: x[1], reverse=True),
            1
        ):
            f.write(f"| {i} | {industry} | {count} |\n")
        f.write("\n")

        # Key Findings
        f.write("## Key Findings\n\n")

        # Find tables with concerning null rates
        tables_with_issues = []
        for table_name, table_results in tables.items():
            high_null_cols = [r for r in table_results if r['null_rate'] > 50]
            if high_null_cols:
                tables_with_issues.append({
                    'table': table_name,
                    'high_null_count': len(high_null_cols),
                    'total_cols': len(table_results)
                })

        if tables_with_issues:
            f.write("### Data Quality Concerns\n\n")
            for issue in sorted(tables_with_issues, key=lambda x: x['high_null_count'], reverse=True):
                f.write(f"- **{issue['table']}**: {issue['high_null_count']}/{issue['total_cols']} ")
                f.write(f"columns have >50% null rate\n")
            f.write("\n")

        # Year coverage summary
        f.write("### Year Coverage Summary\n\n")
        for table_name, table_results in sorted(tables.items()):
            years = table_results[0]['years_covered']
            if years != "N/A":
                f.write(f"- **{table_name}**: {years}\n")
        f.write("\n")

        f.write("---\n\n")
        f.write("*Report generated by data_coverage_scan.py*\n")


def generate_csv_report(all_results: List[Dict[str, Any]], output_path: Path):
    """Generate machine-readable CSV report"""
    print(f"Generating CSV report: {output_path}")

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['table', 'column', 'null_rate', 'years_covered', 'row_count', 'notes']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for result in all_results:
            writer.writerow(result)


def main():
    """Main execution function"""
    print("=" * 60)
    print("Data Coverage Scanner")
    print("=" * 60)
    print()

    # Get database path
    db_path = get_db_path()
    print(f"Database: {db_path}")
    print()

    # Connect to database
    conn = sqlite3.connect(str(db_path))

    try:
        # Tables to analyze
        tables_to_scan = [
            'balance_sheet',
            'income_statement',
            'cash_flow_statement',
            'financial_ratios',
            'stock_price_history',
            'stock_industry'
        ]

        all_results = []
        stock_price_counts = {}
        industry_analysis = {}

        # Scan each table
        print("Scanning tables...")
        for table in tables_to_scan:
            try:
                if table == 'stock_price_history':
                    # Special handling for stock_price_history
                    all_results.extend(analyze_table(conn, table))
                    stock_price_counts = analyze_stock_price_history(conn)
                elif table == 'stock_industry':
                    # Special handling for stock_industry
                    all_results.extend(analyze_table(conn, table))
                    industry_analysis = analyze_stock_industry(conn)
                else:
                    # Standard table analysis
                    all_results.extend(analyze_table(conn, table))
            except sqlite3.OperationalError as e:
                print(f"  ⚠️  Table '{table}' not found or error: {e}")
                continue

        print()

        # Generate output directory
        output_dir = Path(__file__).parent.parent / "analysis" / "reports"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate reports
        md_path = output_dir / "data_coverage_report.md"
        csv_path = output_dir / "data_coverage_report.csv"

        generate_markdown_report(all_results, stock_price_counts, industry_analysis, md_path)
        generate_csv_report(all_results, csv_path)

        print(f"✅ Reports generated successfully!")
        print(f"   Markdown: {md_path}")
        print(f"   CSV: {csv_path}")
        print()

        # Print quick summary
        print("=" * 60)
        print("Quick Summary")
        print("=" * 60)
        print(f"Tables scanned: {len(tables_to_scan)}")
        print(f"Total columns analyzed: {len(all_results)}")
        print(f"Symbols with price data: {len(stock_price_counts)}")
        print(f"Industries covered: {len(industry_analysis.get('stocks_per_industry', {}))}")
        print()

    finally:
        conn.close()


if __name__ == "__main__":
    main()
