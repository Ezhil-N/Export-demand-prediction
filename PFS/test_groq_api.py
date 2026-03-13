#!/usr/bin/env python3
"""
Test script for Groq API integration
"""

import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_groq_api():
    """Test Groq API connection and response"""
    
    api_key = os.getenv('GROQ_API_KEY')
    
    if not api_key:
        print("ERROR: GROQ_API_KEY not found in environment variables")
        return False
    
    print(f"SUCCESS: Found Groq API key: {api_key[:20]}...")
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': [
            {
                'role': 'system',
                'content': 'You are Expo.AI, an export assistant. Respond briefly and professionally.'
            },
            {
                'role': 'user',
                'content': 'Hello! Can you help me with export advice?'
            }
        ],
        'max_tokens': 150,
        'temperature': 0.7
    }
    
    try:
        print("Testing Groq API connection...")
        
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            
            print("SUCCESS: Groq API connection successful!")
            print(f"AI Response: {ai_response}")
            return True
        else:
            print(f"ERROR: API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timeout - API might be slow")
        return False
    except requests.exceptions.ConnectionError:
        print("ERROR: Connection error - Check internet connection")
        return False
    except Exception as e:
        print(f"ERROR: Unexpected error: {e}")
        return False

def test_export_question():
    """Test with an export-specific question"""
    
    api_key = os.getenv('GROQ_API_KEY')
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'llama-3.1-8b-instant',
        'messages': [
            {
                'role': 'system',
                'content': 'You are Expo.AI, an expert export consultant. Provide practical, actionable export advice.'
            },
            {
                'role': 'user',
                'content': 'What are the best markets for exporting electronics from India?'
            }
        ],
        'max_tokens': 300,
        'temperature': 0.7
    }
    
    try:
        print("\nTesting export-specific question...")
        
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result['choices'][0]['message']['content']
            
            print("SUCCESS: Export question test successful!")
            print(f"Export Advice: {ai_response}")
            return True
        else:
            print(f"ERROR: Export test failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"ERROR: Export test error: {e}")
        return False

if __name__ == "__main__":
    print("Groq API Integration Test")
    print("=" * 50)
    
    # Test basic connection
    basic_test = test_groq_api()
    
    if basic_test:
        # Test export-specific functionality
        export_test = test_export_question()
        
        if export_test:
            print("\nAll tests passed! Groq API is ready for Expo.AI")
        else:
            print("\nBasic connection works, but export test failed")
    else:
        print("\nBasic connection failed. Check your API key and internet connection")
    
    print("\nNext steps:")
    print("1. Run your Flask app: python app.py")
    print("2. Navigate to /expo-ai to test the chatbot")
    print("3. Ask export-related questions to test functionality")