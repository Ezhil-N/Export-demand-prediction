#!/usr/bin/env python3
"""
Simple chatbot test script without Unicode issues
"""

import requests
import json

def test_chatbot():
    """Test the chatbot endpoint"""
    
    print("Testing Expo.AI Chatbot")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    # Check if server is running
    try:
        response = requests.get(base_url, timeout=5)
        print("Flask server is running")
    except:
        print("Flask server is not running!")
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
                print("Chatbot is working!")
                print(f"Response: {data.get('response')}")
                print(f"API used: {data.get('api_used', 'Unknown')}")
                return True
            else:
                print("Chatbot returned error:", data.get('error'))
                return False
        else:
            print(f"HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("Request timed out")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = test_chatbot()
    
    if success:
        print("\nChatbot test passed!")
        print("\nTo use the chatbot:")
        print("1. Open browser to http://localhost:5000/expo-ai")
        print("2. Start chatting with Expo.AI!")
    else:
        print("\nChatbot test failed")
        print("Check the Flask app logs for more details")