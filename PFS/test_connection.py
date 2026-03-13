#!/usr/bin/env python3
"""
Simple MongoDB connection test
"""
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables
load_dotenv()

def test_mongodb_connection():
    try:
        # Get MongoDB URI
        mongo_uri = os.getenv('MONGO_URI')
        print(f"Testing connection to: {mongo_uri[:50]}...")
        
        # Create client with simple settings
        client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000
        )
        
        # Test connection
        client.admin.command('ping')
        print("SUCCESS: MongoDB connection successful!")
        
        # Test database access
        db = client.export_prediction_db
        print("SUCCESS: Database access successful!")
        
        # Test collections
        collections = db.list_collection_names()
        print(f"INFO: Available collections: {collections}")
        
        # Test write permission
        test_doc = {"test": "connection", "timestamp": "2024-01-01"}
        result = db.test_collection.insert_one(test_doc)
        print(f"SUCCESS: Write test successful! ID: {result.inserted_id}")
        
        # Clean up test document
        db.test_collection.delete_one({"_id": result.inserted_id})
        print("INFO: Cleanup completed")
        
        client.close()
        return True
        
    except Exception as e:
        print(f"ERROR: Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_mongodb_connection()