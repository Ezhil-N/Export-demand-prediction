#!/usr/bin/env python3
"""
Chatbot API Setup Script
This script helps you configure API keys for the Expo.AI chatbot
"""

import os
import sys

def setup_api_keys():
    print("🤖 Expo.AI Chatbot Setup")
    print("=" * 50)
    print("\nThis script will help you configure API keys for the chatbot.")
    print("You need at least ONE of these API keys for the chatbot to work:\n")
    
    print("1. OpenAI API (Recommended)")
    print("   - Visit: https://platform.openai.com/api-keys")
    print("   - Cost: ~$0.002 per 1K tokens")
    print("   - Best quality responses\n")
    
    print("2. Google Gemini API (Free tier available)")
    print("   - Visit: https://makersuite.google.com/app/apikey")
    print("   - Free tier: 60 requests per minute")
    print("   - Good quality responses\n")
    
    print("3. HuggingFace API (Free)")
    print("   - Visit: https://huggingface.co/settings/tokens")
    print("   - Free tier available")
    print("   - Basic responses\n")
    
    # Read current .env file
    env_path = '.env'
    env_content = ""
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            env_content = f.read()
    
    # Get API keys from user
    apis_configured = 0
    
    print("Enter your API keys (press Enter to skip):")
    print("-" * 40)
    
    # OpenAI
    openai_key = input("OpenAI API Key: ").strip()
    if openai_key:
        env_content = update_env_var(env_content, 'OPENAI_API_KEY', openai_key)
        apis_configured += 1
        print("✅ OpenAI API key configured")
    
    # Gemini
    gemini_key = input("Gemini API Key: ").strip()
    if gemini_key:
        env_content = update_env_var(env_content, 'GEMINI_API_KEY', gemini_key)
        apis_configured += 1
        print("✅ Gemini API key configured")
    
    # HuggingFace
    hf_key = input("HuggingFace API Key: ").strip()
    if hf_key:
        env_content = update_env_var(env_content, 'HUGGINGFACE_API_KEY', hf_key)
        apis_configured += 1
        print("✅ HuggingFace API key configured")
    
    # Save .env file
    if apis_configured > 0:
        with open(env_path, 'w') as f:
            f.write(env_content)
        print(f"\n🎉 Success! {apis_configured} API(s) configured.")
        print("Your chatbot is now ready to use!")
    else:
        print("\n⚠️  No API keys configured.")
        print("The chatbot will use built-in responses only.")
    
    print("\n" + "=" * 50)
    print("Next steps:")
    print("1. Run: python app.py")
    print("2. Visit: http://localhost:5000/expo-ai")
    print("3. Test the chatbot!")

def update_env_var(content, key, value):
    """Update or add environment variable in .env content"""
    lines = content.split('\n')
    updated = False
    
    for i, line in enumerate(lines):
        if line.startswith(f'{key}='):
            lines[i] = f'{key}={value}'
            updated = True
            break
    
    if not updated:
        lines.append(f'{key}={value}')
    
    return '\n'.join(lines)

def test_apis():
    """Test configured APIs"""
    print("\n🧪 Testing API connections...")
    
    # Import after potential .env update
    from dotenv import load_dotenv
    load_dotenv()
    
    import requests
    
    # Test OpenAI
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key and 'your-openai-key' not in openai_key:
        try:
            headers = {'Authorization': f'Bearer {openai_key}'}
            response = requests.get('https://api.openai.com/v1/models', headers=headers, timeout=5)
            if response.status_code == 200:
                print("✅ OpenAI API: Working")
            else:
                print("❌ OpenAI API: Invalid key")
        except:
            print("❌ OpenAI API: Connection failed")
    
    # Test Gemini
    gemini_key = os.getenv('GEMINI_API_KEY')
    if gemini_key and 'your-gemini' not in gemini_key:
        try:
            url = f'https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}'
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print("✅ Gemini API: Working")
            else:
                print("❌ Gemini API: Invalid key")
        except:
            print("❌ Gemini API: Connection failed")
    
    # Test HuggingFace
    hf_key = os.getenv('HUGGINGFACE_API_KEY')
    if hf_key and 'your-huggingface' not in hf_key:
        try:
            headers = {'Authorization': f'Bearer {hf_key}'}
            response = requests.get('https://huggingface.co/api/whoami', headers=headers, timeout=5)
            if response.status_code == 200:
                print("✅ HuggingFace API: Working")
            else:
                print("❌ HuggingFace API: Invalid key")
        except:
            print("❌ HuggingFace API: Connection failed")

if __name__ == "__main__":
    try:
        setup_api_keys()
        
        # Ask if user wants to test APIs
        test_choice = input("\nWould you like to test the API connections? (y/n): ").lower()
        if test_choice == 'y':
            test_apis()
            
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError during setup: {e}")
        sys.exit(1)