#!/usr/bin/env python3
"""Comprehensive verification script for the app"""

import sys
import os

def verify_imports():
    """Verify all required imports work"""
    print("🔍 Verifying imports...")
    
    required_modules = [
        'flask', 'flask_login', 'werkzeug', 
        'pymongo', 'mongomock', 'pandas', 'numpy',
        'sklearn', 'joblib', 'dotenv', 'certifi'
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            missing.append(module)
    
    return len(missing) == 0, missing

def verify_structure():
    """Verify directory structure"""
    print("\n📁 Verifying directory structure...")
    
    required_dirs = [
        'static', 'templates', 'models', 'config', 'uploads', 'logs'
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        path = os.path.join('d:\\projects\\PFS expo1', dir_name)
        if os.path.exists(path):
            print(f"  ✅ {dir_name}")
        else:
            print(f"  ❌ {dir_name} - missing!")
            all_ok = False
    
    return all_ok

def verify_env():
    """Verify .env file exists"""
    print("\n🔑 Verifying environment configuration...")
    
    if os.path.exists('.env'):
        print(f"  ✅ .env file exists")
        return True
    else:
        print(f"  ❌ .env file missing!")
        return False

def verify_models():
    """Verify ML model files"""
    print("\n🤖 Verifying ML models...")
    
    models = [
        'models/demand_model.pkl',
        'models/delivery_model.pkl'
    ]
    
    for model_path in models:
        full_path = os.path.join('d:\\projects\\PFS expo1', model_path)
        if os.path.exists(full_path):
            print(f"  ✅ {model_path}")
        else:
            print(f"  ⚠️  {model_path} - will be trained on startup")

def main():
    """Run all verifications"""
    print("=" * 60)
    print("🚀 AI Export Prediction System - Verification")
    print("=" * 60)
    
    imports_ok, missing = verify_imports()
    struct_ok = verify_structure()
    env_ok = verify_env()
    verify_models()
    
    print("\n" + "=" * 60)
    if imports_ok and struct_ok and env_ok:
        print("✅ All verifications passed!")
        print("\n📋 Next steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:5000")
        return 0
    else:
        print("❌ Some verifications failed!")
        if missing:
            print(f"\nMissing modules: {', '.join(missing)}")
            print("Run: pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())