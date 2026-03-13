#!/usr/bin/env python3
"""
Test script to verify chatbot API functionality
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_groq_api():
    """Test Groq API directly"""
    print("Testing Groq API...")
    
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key or 'your-groq' in api_key:
        print("❌ Groq API key not found or invalid")
        return False
    
    print(f"✓ API Key found: {api_key[:20]}...")
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': [
            {
                'role': 'system',
                'content': 'You are Expo.AI, an intelligent export assistant. Be helpful and concise.'
            },
            {
                'role': 'user',
                'content': 'Hello, can you help me with export advice?'
            }
        ],
        'max_tokens': 200,
        'temperature': 0.7
    }
    
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=15
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            print(f"✅ Groq API working! Response: {ai_response[:100]}...")
            return True
        else:
            print(f"❌ Groq API error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Groq API exception: {e}")
        return False

def test_local_chat_endpoint():
    """Test local Flask chat endpoint"""
    print("\nTesting local Flask chat endpoint...")
    
    try:
        response = requests.post(
            'http://localhost:5000/api/chat',
            json={'message': 'Hello, test message'},
            timeout=10
        )
        
        print(f"Local endpoint status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Local endpoint working! Response: {result}")
            return True
        else:
            print(f"❌ Local endpoint error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to local server. Is Flask app running on localhost:5000?")
        return False
    except Exception as e:
        print(f"❌ Local endpoint exception: {e}")
        return False

def test_fallback_responses():
    """Test fallback response generation"""
    print("\nTesting fallback response generation...")
    
    # Import the function from app.py
    sys.path.append(os.path.dirname(__file__))
    try:
        from app import generate_smart_response
        
        test_messages = [
            "What are the best export markets?",
            "How do I calculate shipping costs?",
            "Tell me about export documentation",
            "What about trade regulations?"
        ]
        
        for message in test_messages:
            response = generate_smart_response(message.lower())
            print(f"✅ Message: '{message}' -> Response: {response[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Fallback response error: {e}")
        return False

def main():
    print("🤖 Chatbot API Test Suite")
    print("=" * 50)
    
    # Test 1: Groq API
    groq_works = test_groq_api()
    
    # Test 2: Local Flask endpoint
    local_works = test_local_chat_endpoint()
    
    # Test 3: Fallback responses
    fallback_works = test_fallback_responses()
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print(f"   Groq API: {'✅ Working' if groq_works else '❌ Failed'}")
    print(f"   Local Endpoint: {'✅ Working' if local_works else '❌ Failed'}")
    print(f"   Fallback Responses: {'✅ Working' if fallback_works else '❌ Failed'}")
    
    if groq_works and local_works:
        print("\n🎉 Chatbot should be fully functional!")
    elif fallback_works:
        print("\n⚠️  Chatbot will work with fallback responses only")
    else:
        print("\n❌ Chatbot has issues that need fixing")
    
    print("\n💡 Troubleshooting Tips:")
    if not groq_works:
        print("   - Check your GROQ_API_KEY in .env file")
        print("   - Verify API key is valid and has credits")
    if not local_works:
        print("   - Make sure Flask app is running: python app.py")
        print("   - Check if port 5000 is available")
    
    return groq_works or fallback_works

if __name__ == "__main__":
    main()