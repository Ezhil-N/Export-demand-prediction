#!/usr/bin/env python3
"""
Simple chatbot test script
"""

import requests
import json
import time

def test_local_chatbot():
    """Test the local Flask chatbot endpoint"""
    
    print("🤖 Testing Expo.AI Chatbot")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    # Check if server is running
    try:
        response = requests.get(base_url, timeout=5)
        print("✅ Flask server is running")
    except:
        print("❌ Flask server is not running!")
        print("Please run: python app.py")
        return False
    
    # Test chatbot endpoint
    test_message = "Hello, can you help me with export advice?"
    
    print(f"\nTesting message: {test_message}")
    print("-" * 30)
    
    try:
        response = requests.post(
            f"{base_url}/api/chat",
            json={"message": test_message},
            timeout=30
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Chatbot is working!")
                print(f"Response: {data.get('response')}")
                print(f"API used: {data.get('api_used', 'Unknown')}")
                return True
            else:
                print("❌ Chatbot returned error:", data.get('error'))
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_multiple_messages():
    """Test multiple messages"""
    
    messages = [
        "What are the best export markets?",
        "How do I calculate shipping costs?",
        "What documents do I need for export?",
        "Tell me about trade regulations"
    ]
    
    print("\n🧪 Testing multiple messages...")
    print("=" * 40)
    
    for i, message in enumerate(messages, 1):
        print(f"\nTest {i}: {message}")
        
        try:
            response = requests.post(
                "http://localhost:5000/api/chat",
                json={"message": message},
                timeout=20
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"✅ Response ({data.get('api_used', 'Unknown')}): {data.get('response')[:100]}...")
                else:
                    print(f"❌ Error: {data.get('error')}")
            else:
                print(f"❌ HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        time.sleep(1)  # Small delay between requests

if __name__ == "__main__":
    success = test_local_chatbot()
    
    if success:
        test_multiple_messages()
        print("\n🎉 All tests completed!")
        print("\nTo use the chatbot:")
        print("1. Open browser to http://localhost:5000/expo-ai")
        print("2. Start chatting with Expo.AI!")
    else:
        print("\n❌ Chatbot test failed")
        print("Check the Flask app logs for more details")