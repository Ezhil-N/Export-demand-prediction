#!/usr/bin/env python
"""Test runner script for PFS Export Prediction System"""

import subprocess
import sys

def run_tests():
    """Run all tests using pytest"""
    print("=" * 70)
    print("PFS Export Prediction System - Unit Test Suite")
    print("=" * 70)
    print()
    
    # Check if pytest is installed
    try:
        import pytest
    except ImportError:
        print("[*] pytest not installed. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest", "pytest-mock", "-q"])
    
    print("[*] Running unit tests...\n")
    
    # Run tests with verbose output
    exit_code = subprocess.run([
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "-ra"  # show summary of all test outcomes
    ]).returncode
    
    print()
    print("=" * 70)
    
    if exit_code == 0:
        print("[SUCCESS] All tests passed!")
    else:
        print(f"[FAILED] Tests failed with exit code {exit_code}")
    
    print("=" * 70)
    
    return exit_code

if __name__ == "__main__":
    sys.exit(run_tests())