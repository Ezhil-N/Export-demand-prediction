#!/usr/bin/env python3
"""
Comprehensive startup script for AI Export Prediction System
Handles setup, verification, and launches the application
"""

import sys
import os
import subprocess
import time

class AppStartup:
    def __init__(self):
        self.root_dir = os.path.dirname(os.path.abspath(__file__))
        self.venv_python = os.path.join(self.root_dir, 'venv', 'Scripts', 'python.exe')
        self.errors = []
        self.warnings = []
    
    def print_header(self, title):
        """Print formatted header"""
        print(f"\n{'=' * 70}")
        print(f"  {title}")
        print(f"{'=' * 70}\n")
    
    def check_python_version(self):
        """Verify Python version is compatible"""
        print("🔍 Checking Python version...")
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.errors.append(f"Python 3.8+ required (found {version.major}.{version.minor})")
            return False
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    
    def check_venv(self):
        """Verify virtual environment exists"""
        print("🔍 Checking virtual environment...")
        if not os.path.exists(self.venv_python):
            self.errors.append("Virtual environment not found")
            return False
        print(f"  ✅ Virtual environment exists")
        return True
    
    def check_dependencies(self):
        """Verify all required packages are installed"""
        print("🔍 Checking dependencies...")
        
        required = [
            'flask', 'flask_login', 'werkzeug', 'pymongo', 'mongomock',
            'pandas', 'numpy', 'sklearn', 'joblib', 'dotenv', 'certifi'
        ]
        
        missing = []
        for pkg in required:
            try:
                __import__(pkg)
                print(f"  ✅ {pkg}")
            except ImportError:
                print(f"  ❌ {pkg}")
                missing.append(pkg)
        
        if missing:
            self.errors.append(f"Missing packages: {', '.join(missing)}")
            print(f"\n  💡 Install with: pip install {' '.join(missing)}")
            return False
        return True
    
    def check_directories(self):
        """Verify required directories exist"""
        print("🔍 Checking directory structure...")
        
        required_dirs = [
            'static', 'templates', 'models', 'config', 'uploads', 'logs'
        ]
        
        all_ok = True
        for dir_name in required_dirs:
            path = os.path.join(self.root_dir, dir_name)
            if os.path.exists(path):
                print(f"  ✅ {dir_name}/")
            else:
                print(f"  ⚠️  Creating {dir_name}/")
                os.makedirs(path, exist_ok=True)
        
        return True
    
    def check_files(self):
        """Verify required files exist"""
        print("🔍 Checking required files...")
        
        required_files = {
            '.env': 'Environment configuration',
            'app.py': 'Main application',
            'config/config.py': 'Configuration module',
            'models/demand_predictor.py': 'Demand predictor model',
            'models/delivery_predictor.py': 'Delivery predictor model',
        }
        
        all_ok = True
        for file_path, description in required_files.items():
            full_path = os.path.join(self.root_dir, file_path)
            if os.path.exists(full_path):
                print(f"  ✅ {file_path}")
            else:
                print(f"  ❌ {file_path} - {description}")
                self.errors.append(f"Missing: {file_path}")
                all_ok = False
        
        return all_ok
    
    def test_app_import(self):
        """Test if the app module can be imported"""
        print("🔍 Testing app import...")
        
        try:
            sys.path.insert(0, self.root_dir)
            import app as test_app
            print(f"  ✅ App module imported successfully")
            
            # Check components
            if test_app.demand_model:
                status = "trained" if test_app.demand_model.is_trained else "will train"
                print(f"  ✅ Demand model ({status})")
            
            if test_app.delivery_model:
                status = "trained" if test_app.delivery_model.is_trained else "will train"
                print(f"  ✅ Delivery model ({status})")
            
            if test_app.mongo:
                print(f"  ✅ MongoDB: available")
            else:
                self.warnings.append("MongoDB not available, using mongomock fallback")
                print(f"  ⚠️  Using mongomock fallback")
            
            return True
        except Exception as e:
            self.errors.append(f"App import failed: {str(e)}")
            print(f"  ❌ Import failed: {e}")
            return False
    
    def verify_all(self):
        """Run all verification checks"""
        self.print_header("🚀 SYSTEM VERIFICATION")
        
        checks = [
            ("Python Version", self.check_python_version),
            ("Virtual Environment", self.check_venv),
            ("Dependencies", self.check_dependencies),
            ("Directories", self.check_directories),
            ("Required Files", self.check_files),
            ("App Import", self.test_app_import),
        ]
        
        for check_name, check_func in checks:
            try:
                if not check_func():
                    print(f"  ⚠️  {check_name} check failed\n")
            except Exception as e:
                self.errors.append(f"{check_name} check error: {str(e)}")
                print(f"  ❌ {check_name} error: {e}\n")
        
        return len(self.errors) == 0
    
    def print_summary(self):
        """Print verification summary"""
        self.print_header("📋 VERIFICATION SUMMARY")
        
        if not self.errors and not self.warnings:
            print("✅ All checks passed! System is ready to run.\n")
            return True
        
        if self.warnings:
            print(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
            print()
        
        if self.errors:
            print(f"❌ ERRORS ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                print(f"  {i}. {error}")
            print()
            print("💡 Fix the errors above before running the application.\n")
            return False
        
        return True
    
    def start_app(self):
        """Start the Flask application"""
        self.print_header("🚀 STARTING APPLICATION")
        
        print("Starting Flask development server...")
        print("📍 Server will be available at: http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server\n")
        
        try:
            os.chdir(self.root_dir)
            subprocess.run([self.venv_python, 'app.py'], check=False)
        except KeyboardInterrupt:
            print("\n\n👋 Server stopped by user")
            return True
        except Exception as e:
            print(f"❌ Failed to start app: {e}")
            return False
    
    def run(self):
        """Main startup flow"""
        print("\n")
        print("╔" + "═" * 68 + "╗")
        print("║" + " " * 10 + "🚀 AI EXPORT PREDICTION SYSTEM" + " " * 28 + "║")
        print("║" + " " * 15 + "Version 1.0 - Production Ready" + " " * 23 + "║")
        print("╚" + "═" * 68 + "╝")
        
        # Run verification
        if not self.verify_all():
            if not self.print_summary():
                return 1
        
        if not self.print_summary():
            return 1
        
        # Ask to proceed
        print("\n📋 Ready to start? (Press Enter to continue, or Ctrl+C to cancel)\n")
        try:
            input()
        except KeyboardInterrupt:
            print("\n\n👋 Startup cancelled by user")
            return 0
        
        # Start the app
        success = self.start_app()
        return 0 if success else 1

def main():
    """Entry point"""
    startup = AppStartup()
    return startup.run()

if __name__ == '__main__':
    sys.exit(main())