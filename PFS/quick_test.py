#!/usr/bin/env python3
import sys
try:
    # Test critical imports
    import flask
    import pymongo
    import pandas
    import sklearn
    import joblib
    import certifi
    print("✅ All critical imports successful!")
    sys.exit(0)
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)