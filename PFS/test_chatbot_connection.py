#!/usr/bin/env python3
"""
Test script to check chatbot API connections
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_groq_api():
    """Test Groq API connection"""
    print("Testing Groq API...")
    
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key or 'your-groq' in api_key:
        print("Groq API key not configured properly")
        return False
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': [
            {
                'role': 'system',
                'content': 'You are a helpful assistant.'
            },
            {
                'role': 'user',
                'content': 'Hello, can you help me with exports?'
            }
        ],
        'max_tokens': 100,
        'temperature': 0.7
    }
    
    try:
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("Groq API connection successful!")
            print(f"Response: {result['choices'][0]['message']['content'][:100]}...")
            return True
        else:
            print(f"Groq API error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"Groq API connection failed: {e}")
        return False

def test_openai_api():
    """Test OpenAI API connection"""
    print("\nTesting OpenAI API...")
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or 'your-openai-key' in api_key:
        print("OpenAI API key not configured properly")
        return False
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'gpt-3.5-turbo',
        'messages': [
            {
                'role': 'user',
                'content': 'Hello, test message'
            }
        ],
        'max_tokens': 50
    }
    
    try:
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("OpenAI API connection successful!")
            print(f"Response: {result['choices'][0]['message']['content'][:100]}...")
            return True
        else:
            print(f"OpenAI API error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"OpenAI API connection failed: {e}")
        return False

def test_flask_chat_endpoint():
    """Test the Flask chat endpoint"""
    print("\nTesting Flask chat endpoint...")
    
    try:
        response = requests.post(
            'http://localhost:5000/api/chat',
            json={'message': 'Hello, test message'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("Flask chat endpoint working!")
                print(f"Response: {result.get('response', '')[:100]}...")
                return True
            else:
                print(f"Flask chat endpoint error: {result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"Flask chat endpoint HTTP error: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("Flask app not running. Please start the Flask app first.")
        return False
    except Exception as e:
        print(f"Flask chat endpoint test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Chatbot API Connection Test")
    print("=" * 40)
    
    # Test individual APIs
    groq_working = test_groq_api()
    openai_working = test_openai_api()
    
    # Test Flask endpoint (requires app to be running)
    flask_working = test_flask_chat_endpoint()
    
    print("\n" + "=" * 40)
    print("Test Results Summary:")
    print(f"Groq API: {'Working' if groq_working else 'Failed'}")
    print(f"OpenAI API: {'Working' if openai_working else 'Failed'}")
    print(f"Flask Endpoint: {'Working' if flask_working else 'Failed'}")
    
    if groq_working or openai_working:
        print("\nAt least one API is working - chatbot should function!")
    else:
        print("\nNo APIs are working - chatbot will use fallback responses")
    
    if not flask_working:
        print("\nTo test Flask endpoint, run: python app.py")

if __name__ == "__main__":
    main()