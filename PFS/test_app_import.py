#!/usr/bin/env python3
"""Test if app imports correctly"""

try:
    print("Testing imports...")
    import app
    print("✅ App imports successfully")
except Exception as e:
    print(f"❌ Import error: {e}")
    import traceback
    traceback.print_exc()