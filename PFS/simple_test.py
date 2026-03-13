import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

try:
    uri = os.getenv('MONGO_URI')
    print("Connecting to MongoDB...")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print("SUCCESS: Connected to MongoDB!")
    
    db = client.export_prediction_db
    print("SUCCESS: Database accessible!")
    
    # Create test user
    test_user = {
        "username": "test",
        "email": "test@example.com", 
        "password": "test123",
        "role": "exporter"
    }
    
    result = db.users.insert_one(test_user)
    print(f"SUCCESS: Test user created with ID: {result.inserted_id}")
    
except Exception as e:
    print(f"ERROR: {e}")