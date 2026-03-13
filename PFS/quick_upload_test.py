#!/usr/bin/env python3
"""
Quick Upload Test - Minimal Flask test
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_upload_route():
    print("=== Quick Upload Route Test ===")
    
    try:
        # Import app
        import app
        
        # Create test client
        client = app.app.test_client()
        
        # Test GET /upload
        print("Testing GET /upload...")
        response = client.get('/upload')
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Upload page loads successfully")
        elif response.status_code in [301, 302]:
            print("⚠️  Redirected (login required)")
            # Follow redirect
            response = client.get('/upload', follow_redirects=True)
            print(f"After redirect: {response.status_code}")
        
        # Test file upload (without login)
        print("\nTesting file upload...")
        
        # Create test CSV data
        csv_data = b"product,country,quantity,date\nElectronics,USA,100,2024-01-15"
        
        response = client.post('/upload', 
                             data={'file': (csv_data, 'test.csv')},
                             content_type='multipart/form-data')
        
        print(f"Upload status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Upload processed")
        elif response.status_code in [301, 302]:
            print("⚠️  Upload redirected (likely to login)")
        else:
            print(f"❌ Upload failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_upload_route()