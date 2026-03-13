#!/usr/bin/env python3
"""
Test Flask routes
"""

import requests

def test_routes():
    base_url = "http://localhost:5000"
    
    routes_to_test = [
        "/",
        "/expo-ai", 
        "/predictions",
        "/upload",
        "/api/chat"
    ]
    
    print("Testing Flask routes...")
    print("=" * 40)
    
    for route in routes_to_test:
        try:
            url = f"{base_url}{route}"
            response = requests.get(url, timeout=5)
            status = "[OK]" if response.status_code == 200 else f"[{response.status_code}]"
            print(f"{route:<15} {status}")
        except Exception as e:
            print(f"{route:<15} [ERROR]: {e}")

if __name__ == "__main__":
    test_routes()