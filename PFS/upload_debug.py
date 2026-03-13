#!/usr/bin/env python3
"""
CSV Upload Debug Tool - Simple version
"""

import pandas as pd
import os
from datetime import datetime

def test_csv_upload():
    print("=== CSV Upload Debug Tool ===")
    print()
    
    # Test 1: Check upload folder
    upload_folder = "uploads"
    if not os.path.exists(upload_folder):
        print("[X] Issue 1: Upload folder doesn't exist")
        print("    Solution: Creating upload folder...")
        os.makedirs(upload_folder, exist_ok=True)
        print("    [OK] Upload folder created")
        print()
    else:
        print("[OK] Upload folder exists")
        print()
    
    # Test 2: Create a valid test CSV
    print("Creating test CSV file...")
    test_data = {
        'product': ['Electronics', 'Textiles', 'Machinery'],
        'country': ['USA', 'Germany', 'Japan'],
        'quantity': [1500, 800, 300],
        'date': ['2024-01-15', '2024-01-20', '2024-01-25'],
        'delivery_days': [18, 12, 25]
    }
    
    test_df = pd.DataFrame(test_data)
    test_file = "test_upload_valid.csv"
    test_df.to_csv(test_file, index=False)
    print(f"[OK] Created valid test file: {test_file}")
    
    # Test 3: Validate CSV structure
    try:
        df = pd.read_csv(test_file)
        print(f"[OK] CSV readable - {len(df)} rows, {len(df.columns)} columns")
        print(f"     Columns: {list(df.columns)}")
        
        # Check required columns
        required_cols = ['product', 'country', 'quantity', 'date']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"[X] Missing required columns: {missing_cols}")
        else:
            print("[OK] All required columns present")
            
        # Test date parsing
        try:
            df['date'] = pd.to_datetime(df['date'])
            print("[OK] Date format valid")
        except Exception as e:
            print(f"[X] Date parsing error: {e}")
            
        # Test quantity conversion
        try:
            df['quantity'] = pd.to_numeric(df['quantity'])
            print("[OK] Quantity format valid")
        except Exception as e:
            print(f"[X] Quantity parsing error: {e}")
            
    except Exception as e:
        print(f"[X] CSV reading error: {e}")
    
    print()
    print("=== Common Issues & Solutions ===")
    print("1. File Format:")
    print("   - Use .csv extension")
    print("   - Ensure UTF-8 encoding")
    print("   - Use comma separators")
    
    print()
    print("2. Required Columns (case-sensitive):")
    print("   - product")
    print("   - country") 
    print("   - quantity (numeric)")
    print("   - date (YYYY-MM-DD format)")
    
    print()
    print("3. File Size:")
    print("   - Maximum 16MB")
    print("   - Check file size before upload")
    
    print()
    print("4. Data Quality:")
    print("   - No empty required fields")
    print("   - Valid date formats")
    print("   - Numeric quantities")
    
    return test_file

def create_sample_files():
    print()
    print("=== Creating Sample Files ===")
    
    # Valid sample
    valid_data = {
        'product': ['Electronics', 'Textiles', 'Machinery', 'Food Products', 'Chemicals'],
        'country': ['USA', 'Germany', 'Japan', 'Canada', 'UK'],
        'quantity': [1500, 800, 300, 1200, 600],
        'date': ['2024-01-15', '2024-01-20', '2024-01-25', '2024-02-01', '2024-02-05'],
        'delivery_days': [18, 12, 25, 14, 16]
    }
    
    valid_df = pd.DataFrame(valid_data)
    valid_file = "sample_valid_upload.csv"
    valid_df.to_csv(valid_file, index=False)
    print(f"[OK] Created: {valid_file}")
    
    # Minimal required columns only
    minimal_data = {
        'product': ['Electronics', 'Textiles'],
        'country': ['USA', 'Germany'],
        'quantity': [1500, 800],
        'date': ['2024-01-15', '2024-01-20']
    }
    
    minimal_df = pd.DataFrame(minimal_data)
    minimal_file = "sample_minimal_upload.csv"
    minimal_df.to_csv(minimal_file, index=False)
    print(f"[OK] Created: {minimal_file}")
    
    print()
    print("Sample files created successfully!")
    print(f"Try uploading: {valid_file} or {minimal_file}")

if __name__ == "__main__":
    test_file = test_csv_upload()
    create_sample_files()
    
    print()
    print("=== Next Steps ===")
    print("1. Try uploading the generated sample files")
    print("2. Check browser console for JavaScript errors")
    print("3. Check Flask logs for server errors")
    print("4. Verify MongoDB connection")