import requests
import json

def test_chat_api():
    url = "http://127.0.0.1:5000/api/chat"
    
    test_messages = [
        "hello",
        "export markets",
        "shipping costs",
        "help"
    ]
    
    for message in test_messages:
        try:
            response = requests.post(url, 
                json={"message": message},
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            
            print(f"Message: {message}")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            print("-" * 50)
            
        except requests.exceptions.ConnectionError:
            print(f"Connection failed for message: {message}")
            print("Server may not be running")
            break
        except Exception as e:
            print(f"Error for message '{message}': {e}")

if __name__ == "__main__":
    test_chat_api()