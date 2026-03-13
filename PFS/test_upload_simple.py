#!/usr/bin/env python3
"""
Simple CSV Upload Test
"""

import requests
import os

def test_upload():
    print("=== Testing CSV Upload ===")
    
    # Check if sample file exists
    sample_file = "sample_valid_upload.csv"
    if not os.path.exists(sample_file):
        print(f"❌ Sample file {sample_file} not found")
        print("Run upload_debug.py first to create sample files")
        return
    
    print(f"✅ Found sample file: {sample_file}")
    
    # Test upload endpoint
    url = "http://localhost:5000/upload"
    
    try:
        # First test GET request
        print("Testing GET /upload...")
        response = requests.get(url, timeout=5)
        print(f"GET Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Upload page accessible")
        elif response.status_code in [301, 302]:
            print("⚠️  Redirected (likely to login)")
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask app")
        print("Make sure Flask app is running: python app.py")
        return
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Test file upload
    try:
        print("\nTesting file upload...")
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file, f, 'text/csv')}
            response = requests.post(url, files=files, timeout=10)
            
        print(f"POST Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Upload successful")
        elif response.status_code in [301, 302]:
            print("⚠️  Redirected (check login requirement)")
        else:
            print(f"❌ Upload failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Upload error: {e}")

if __name__ == "__main__":
    test_upload()