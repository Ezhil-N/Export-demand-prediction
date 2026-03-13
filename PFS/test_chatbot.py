#!/usr/bin/env python3
"""
Test script for the Expo.AI chatbot
"""

import requests
import json
import time

def test_chatbot_api():
    """Test the chatbot API endpoint"""
    
    print("🧪 Testing Expo.AI Chatbot")
    print("=" * 40)
    
    # Test messages
    test_messages = [
        "Hello, what can you help me with?",
        "What are the best export markets for electronics?",
        "How do I calculate shipping costs?",
        "What documents do I need for export?",
        "Tell me about trade regulations"
    ]
    
    base_url = "http://localhost:5000"
    
    print("Testing chatbot responses...\n")
    
    for i, message in enumerate(test_messages, 1):
        print(f"Test {i}: {message}")
        print("-" * 30)
        
        try:
            response = requests.post(
                f"{base_url}/api/chat",
                json={"message": message},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print("✅ Response received:")
                    print(data.get('response', 'No response content'))
                else:
                    print("❌ API returned error:", data.get('error'))
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed. Is the Flask app running?")
            print("   Run: python app.py")
            break
        except requests.exceptions.Timeout:
            print("❌ Request timed out")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "="*50 + "\n")
        time.sleep(1)  # Small delay between requests

def check_server_status():
    """Check if the Flask server is running"""
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        return True
    except:
        return False

if __name__ == "__main__":
    print("Checking server status...")
    
    if not check_server_status():
        print("❌ Flask server is not running!")
        print("\nTo start the server:")
        print("1. Open terminal in project directory")
        print("2. Run: python app.py")
        print("3. Wait for 'Running on http://127.0.0.1:5000'")
        print("4. Run this test again")
    else:
        print("✅ Server is running!")
        test_chatbot_api()