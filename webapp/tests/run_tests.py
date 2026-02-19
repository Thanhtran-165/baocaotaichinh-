#!/usr/bin/env python3
"""
Test runner script for financial formula unit tests.

This script provides convenient ways to run the test suite:
1. Run all tests
2. Run specific test classes
3. Run with verbose output
4. Run with coverage report

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py -v                 # Verbose output
    python run_tests.py -k "test_ccc"      # Run tests matching pattern
    python run_tests.py --coverage         # Run with coverage report
    python run_tests.py --report           # Generate HTML report
"""

import sys
import subprocess
from pathlib import Path


def run_tests(args):
    """Run pytest with specified arguments."""
    # Get the directory containing this script
    test_dir = Path(__file__).parent

    # Base pytest command
    cmd = ['python3', '-m', 'pytest', str(test_dir)]

    # Add additional arguments
    if args:
        cmd.extend(args)

    # Print command being run
    print(f"Running: {' '.join(cmd)}\n")

    # Run the command
    result = subprocess.run(cmd, cwd=test_dir.parent)

    return result.returncode


def run_with_coverage():
    """Run tests with coverage report."""
    test_dir = Path(__file__).parent

    cmd = [
        'python3', '-m', 'pytest',
        str(test_dir),
        '--cov=analysis',
        '--cov-report=term-missing',
        '--cov-report=html:htmlcov',
        '-v'
    ]

    print(f"Running: {' '.join(cmd)}\n")
    print("Coverage report will be generated in: htmlcov/\n")

    result = subprocess.run(cmd, cwd=test_dir.parent)

    return result.returncode


def run_with_html_report():
    """Run tests and generate HTML report."""
    test_dir = Path(__file__).parent

    cmd = [
        'python3', '-m', 'pytest',
        str(test_dir),
        '--html=test_report.html',
        '--self-contained-html',
        '-v'
    ]

    print(f"Running: {' '.join(cmd)}\n")
    print("HTML report will be generated in: test_report.html\n")

    result = subprocess.run(cmd, cwd=test_dir.parent)

    return result.returncode


def main():
    """Main entry point for test runner."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Run financial formula unit tests'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Run tests with verbose output'
    )
    parser.add_argument(
        '-k', '--keyword',
        type=str,
        help='Run tests matching keyword/pattern'
    )
    parser.add_argument(
        '--coverage',
        action='store_true',
        help='Run tests with coverage report'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='Generate HTML test report'
    )
    parser.add_argument(
        '--class',
        dest='test_class',
        type=str,
        help='Run specific test class (e.g., TestCashConversionCycle)'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available tests'
    )

    args = parser.parse_args()

    # Handle special options
    if args.coverage:
        print("=" * 70)
        print("Running tests with coverage report...")
        print("=" * 70 + "\n")
        return run_with_coverage()

    if args.report:
        print("=" * 70)
        print("Running tests with HTML report generation...")
        print("=" * 70 + "\n")
        return run_with_html_report()

    if args.list:
        print("=" * 70)
        print("Available tests:")
        print("=" * 70 + "\n")
        return run_tests(['--collect-only', '-q'])

    # Build pytest arguments
    pytest_args = []

    if args.verbose:
        pytest_args.append('-v')

    if args.keyword:
        pytest_args.extend(['-k', args.keyword])

    if args.test_class:
        pytest_args.append(f'test_financial_formulas.py::{args.test_class}')

    # Run tests
    print("=" * 70)
    print("Running Financial Formula Unit Tests")
    print("=" * 70 + "\n")

    returncode = run_tests(pytest_args)

    # Print summary
    print("\n" + "=" * 70)
    if returncode == 0:
        print("All tests passed!")
    else:
        print(f"Tests failed with return code: {returncode}")
    print("=" * 70)

    return returncode


if __name__ == '__main__':
    sys.exit(main())
