#!/usr/bin/env python3
"""
Debug chatbot issues
"""

import os
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_groq_api_directly():
    """Test Groq API directly"""
    print("[DEBUG] Testing Groq API directly...")
    
    api_key = os.getenv('GROQ_API_KEY')
    print(f"API Key found: {'Yes' if api_key else 'No'}")
    
    if not api_key:
        print("[ERROR] No Groq API key found in environment")
        return False
    
    if 'your-groq' in api_key or len(api_key) < 20:
        print("[ERROR] Groq API key appears to be placeholder")
        return False
    
    print(f"API Key length: {len(api_key)} characters")
    print(f"API Key starts with: {api_key[:10]}...")
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': [
            {
                'role': 'user',
                'content': 'Hello, can you help me with export advice?'
            }
        ],
        'max_tokens': 100,
        'temperature': 0.7
    }
    
    try:
        print("[INFO] Making API request to Groq...")
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                ai_response = result['choices'][0]['message']['content']
                print(f"[SUCCESS] Groq API working! Response: {ai_response[:100]}...")
                return True
            else:
                print("[ERROR] No choices in Groq response")
                print(f"Response: {result}")
                return False
        else:
            print(f"[ERROR] Groq API error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Groq API exception: {e}")
        return False

def test_flask_server():
    """Test if Flask server is running"""
    print("\n[DEBUG] Testing Flask server...")
    
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        print(f"[SUCCESS] Flask server is running (status: {response.status_code})")
        return True
    except requests.exceptions.ConnectionError:
        print("[ERROR] Flask server is not running!")
        print("Please start the server with: python app.py")
        return False
    except Exception as e:
        print(f"[ERROR] Error connecting to Flask server: {e}")
        return False

def test_chat_endpoint():
    """Test the chat endpoint"""
    print("\n[DEBUG] Testing chat endpoint...")
    
    try:
        response = requests.post(
            "http://localhost:5000/api/chat",
            json={"message": "Hello, test message"},
            timeout=30
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Response: {data.get('response', 'No response')[:100]}...")
            print(f"API used: {data.get('api_used', 'Unknown')}")
            
            if data.get('success'):
                print("[SUCCESS] Chat endpoint is working!")
                return True
            else:
                print(f"[ERROR] Chat endpoint returned error: {data.get('error')}")
                return False
        else:
            print(f"[ERROR] Chat endpoint HTTP error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Chat endpoint exception: {e}")
        return False

def test_chat_page():
    """Test if chat page loads"""
    print("\n[DEBUG] Testing chat page...")
    
    try:
        response = requests.get("http://localhost:5000/expo-ai", timeout=5)
        print(f"Chat page status: {response.status_code}")
        
        if response.status_code == 200:
            print("[SUCCESS] Chat page loads successfully")
            return True
        else:
            print(f"[ERROR] Chat page error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Chat page exception: {e}")
        return False

def main():
    print("[CHATBOT] Diagnostic Tool")
    print("=" * 50)
    
    # Test 1: Groq API directly
    groq_works = test_groq_api_directly()
    
    # Test 2: Flask server
    flask_works = test_flask_server()
    
    if not flask_works:
        print("\n[ERROR] Cannot proceed with further tests - Flask server not running")
        return
    
    # Test 3: Chat endpoint
    chat_works = test_chat_endpoint()
    
    # Test 4: Chat page
    page_works = test_chat_page()
    
    # Summary
    print("\n[SUMMARY] DIAGNOSTIC RESULTS")
    print("=" * 30)
    print(f"Groq API Direct: {'[OK] Working' if groq_works else '[FAIL] Failed'}")
    print(f"Flask Server: {'[OK] Running' if flask_works else '[FAIL] Not Running'}")
    print(f"Chat Endpoint: {'[OK] Working' if chat_works else '[FAIL] Failed'}")
    print(f"Chat Page: {'[OK] Loading' if page_works else '[FAIL] Failed'}")
    
    if all([groq_works, flask_works, chat_works, page_works]):
        print("\n[SUCCESS] All systems working! Chatbot should be functional.")
        print("Visit: http://localhost:5000/expo-ai")
    else:
        print("\n[WARNING] Issues detected. Recommendations:")
        if not groq_works:
            print("- Check Groq API key in .env file")
            print("- Verify API key is valid and has credits")
        if not flask_works:
            print("- Start Flask server: python app.py")
        if not chat_works:
            print("- Check Flask app logs for errors")
            print("- Verify /api/chat route is properly defined")
        if not page_works:
            print("- Check if expo-ai-chat.html template exists")

if __name__ == "__main__":
    main()