#!/usr/bin/env python3
"""
Simple test to check if chatbot routes are accessible
"""

import requests
import json

def test_chatbot_routes():
    """Test chatbot-related routes"""
    base_url = "http://localhost:5000"
    
    print("Testing chatbot routes...")
    print("=" * 50)
    
    # Test 1: Check if expo-ai page is accessible
    try:
        response = requests.get(f"{base_url}/expo-ai", timeout=5)
        print(f"GET /expo-ai: {response.status_code}")
        if response.status_code == 200:
            print("SUCCESS: Expo AI chat page is accessible")
            return True
        else:
            print(f"ERROR: Expo AI page returned {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to Flask server. Is it running on localhost:5000?")
        return False
    except Exception as e:
        print(f"ERROR: Error accessing expo-ai page: {e}")
        return False

def test_chat_api():
    """Test chat API endpoint"""
    try:
        test_message = {"message": "Hello, this is a test"}
        response = requests.post(
            "http://localhost:5000/api/chat", 
            json=test_message,
            timeout=10
        )
        print(f"POST /api/chat: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("SUCCESS: Chat API endpoint is working")
                print(f"Response preview: {result.get('response', '')[:100]}...")
                return True
            else:
                print(f"ERROR: Chat API returned error: {result.get('error', 'Unknown error')}")
        else:
            print(f"ERROR: Chat API returned {response.status_code}")
            
    except Exception as e:
        print(f"ERROR: Error testing chat API: {e}")
    
    return False

if __name__ == "__main__":
    print("Chatbot Route Accessibility Test")
    print("=" * 50)
    
    # Test route accessibility
    page_accessible = test_chatbot_routes()
    
    if page_accessible:
        print("\nTesting chat API...")
        api_works = test_chat_api()
        
        if api_works:
            print("\nSUCCESS: Chatbot is fully accessible and working!")
        else:
            print("\nWARNING: Chat page accessible but API may have issues")
    else:
        print("\nERROR: Chatbot routes are not accessible")
    
    print("\nNext steps:")
    print("1. Make sure Flask app is running: python app.py")
    print("2. Visit http://localhost:5000/expo-ai to test the chat interface")
    print("3. Check server logs for any errors")