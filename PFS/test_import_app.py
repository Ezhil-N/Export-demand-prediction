#!/usr/bin/env python3
"""Test if the main app module imports without errors"""

import sys
import os

# Set up paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing app import...")
    import app
    print("✅ App imported successfully!")
    print(f"   - Flask app: {app.app}")
    print(f"   - Demand model: {'Loaded' if app.demand_model and app.demand_model.is_trained else 'Will train on startup'}")
    print(f"   - Delivery model: {'Loaded' if app.delivery_model and app.delivery_model.is_trained else 'Will train on startup'}")
    print(f"   - MongoDB: {'Connected' if app.mongo and app.mongo.db else 'Will use mongomock'}")
    sys.exit(0)
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)