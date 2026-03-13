#!/usr/bin/env python3
"""
Quick test to check if chatbot routes are accessible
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
            print("✅ Expo AI chat page is accessible")
        else:
            print(f"❌ Expo AI page returned {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask server. Is it running on localhost:5000?")
        return False
    except Exception as e:
        print(f"❌ Error accessing expo-ai page: {e}")
    
    # Test 2: Check if chat API endpoint is accessible
    try:
        test_message = {"message": "Hello, this is a test"}
        response = requests.post(
            f"{base_url}/api/chat", 
            json=test_message,
            timeout=10
        )
        print(f"POST /api/chat: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ Chat API endpoint is working")
                print(f"Response: {result.get('response', '')[:100]}...")
                return True
            else:
                print(f"❌ Chat API returned error: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Chat API returned {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing chat API: {e}")
    
    return False

def test_fallback_only():
    """Test if fallback responses work without external APIs"""
    try:
        test_message = {"message": "What are export opportunities?"}
        response = requests.post(
            "http://localhost:5000/api/chat", 
            json=test_message,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success') and 'export' in result.get('response', '').lower():
                print("✅ Fallback responses are working")
                return True
        
        print("❌ Fallback responses not working properly")
        return False
        
    except Exception as e:
        print(f"❌ Error testing fallback: {e}")
        return False

if __name__ == "__main__":
    print("🤖 Chatbot Route Accessibility Test")
    print("=" * 50)
    
    # Test basic route accessibility
    routes_work = test_chatbot_routes()
    
    if routes_work:
        print("\n🎉 Chatbot routes are accessible and working!")
    else:
        print("\n⚠️ Testing fallback functionality...")
        fallback_works = test_fallback_only()
        
        if fallback_works:
            print("✅ Chatbot will work with fallback responses")
        else:
            print("❌ Chatbot routes have issues")
    
    print("\n💡 Next steps:")
    print("1. Make sure Flask app is running: python app.py")
    print("2. Visit http://localhost:5000/expo-ai to test the chat interface")
    print("3. Check .env file for API keys if external AI services needed")