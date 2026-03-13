#!/usr/bin/env python3
"""
Setup script for AI-Powered Export Demand & Delivery Time Prediction System
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"📋 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def check_mongodb():
    """Check if MongoDB is available"""
    try:
        result = subprocess.run(['mongod', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ MongoDB detected")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️ MongoDB not detected. Please install MongoDB or use MongoDB Atlas")
    return False

def create_virtual_environment():
    """Create and activate virtual environment"""
    if not os.path.exists('venv'):
        return run_command('python -m venv venv', 'Creating virtual environment')
    else:
        print("✅ Virtual environment already exists")
        return True

def install_dependencies():
    """Install Python dependencies"""
    venv_python = 'venv\\Scripts\\python' if os.name == 'nt' else 'venv/bin/python'
    venv_pip = 'venv\\Scripts\\pip' if os.name == 'nt' else 'venv/bin/pip'
    
    return run_command(f'{venv_pip} install -r requirements.txt', 'Installing Python dependencies')

def create_directories():
    """Create necessary directories"""
    directories = ['uploads', 'logs', 'models/saved']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ Created necessary directories")
    return True

def setup_environment():
    """Set up environment variables"""
    if not os.path.exists('.env'):
        if os.path.exists('.env.example'):
            shutil.copy('.env.example', '.env')
            print("✅ Created .env file from .env.example")
            print("⚠️ Please edit .env file with your configuration")
        else:
            # Create a basic .env file
            with open('.env', 'w') as f:
                f.write('SECRET_KEY=change-this-in-production\n')
                f.write('MONGO_URI=mongodb://localhost:27017/export_prediction_db\n')
                f.write('FLASK_ENV=development\n')
                f.write('FLASK_DEBUG=True\n')
            print("✅ Created basic .env file")
            print("⚠️ Please edit .env file with your configuration")
    else:
        print("✅ .env file already exists")
    
    return True

def test_installation():
    """Test if the installation works"""
    venv_python = 'venv\\Scripts\\python' if os.name == 'nt' else 'venv/bin/python'
    
    test_script = '''
import sys
try:
    import flask
    import pymongo
    import pandas
    import sklearn
    print("✅ All required packages imported successfully")
    sys.exit(0)
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)
'''
    
    with open('test_imports.py', 'w') as f:
        f.write(test_script)
    
    success = run_command(f'{venv_python} test_imports.py', 'Testing installation')
    
    # Clean up test file
    if os.path.exists('test_imports.py'):
        os.remove('test_imports.py')
    
    return success

def main():
    """Main setup function"""
    print("🚀 Setting up AI-Powered Export Prediction System")
    print("=" * 60)
    
    # Step 1: Check Python version
    if not check_python_version():
        return False
    
    # Step 2: Check MongoDB (optional)
    check_mongodb()
    
    # Step 3: Create virtual environment
    if not create_virtual_environment():
        return False
    
    # Step 4: Install dependencies
    if not install_dependencies():
        return False
    
    # Step 5: Create directories
    if not create_directories():
        return False
    
    # Step 6: Setup environment
    if not setup_environment():
        return False
    
    # Step 7: Test installation
    if not test_installation():
        return False
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. Edit .env file with your MongoDB URI and other settings")
    print("2. Start MongoDB (if using local installation)")
    print("3. Activate virtual environment:")
    
    if os.name == 'nt':
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    
    print("4. Run the application:")
    print("   python app.py")
    print("5. Open http://localhost:5000 in your browser")
    
    print("\n🔧 Optional:")
    print("- Train ML models with sample data:")
    print("   python models/demand_predictor.py")
    print("   python models/delivery_predictor.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)