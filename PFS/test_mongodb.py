#!/usr/bin/env python3
"""
Test MongoDB Atlas connection for AI Export Prediction System
"""

import os
import sys
from pymongo import MongoClient
from dotenv import load_dotenv
import certifi

def test_mongodb_connection():
    """Test the MongoDB Atlas connection"""
    print("🔍 Testing MongoDB Atlas connection...")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    # Get MongoDB URI
    mongo_uri = os.getenv('MONGO_URI')
    if not mongo_uri:
        print("❌ MONGO_URI not found in .env file")
        return False
    
    print(f"📍 Connecting to MongoDB Atlas...")
    print(f"🔗 Database: export_prediction_db")
    
    try:
        # Create MongoDB client with trusted CA bundle
        client = MongoClient(mongo_uri, tlsCAFile=certifi.where())
        
        # Test the connection
        client.admin.command('ping')
        print("✅ Successfully connected to MongoDB Atlas!")
        
        # Get database
        db = client.export_prediction_db
        
        # Test database operations
        print("\n📋 Testing database operations...")
        
        # Test collections
        collections = ['users', 'exports', 'predictions']
        for collection_name in collections:
            collection = db[collection_name]
            count = collection.count_documents({})
            print(f"   📁 {collection_name}: {count} documents")
        
        # Test write operation
        test_collection = db.connection_test
        test_doc = {"test": "connection", "timestamp": "2024"}
        result = test_collection.insert_one(test_doc)
        print(f"✅ Test write successful: {result.inserted_id}")
        
        # Clean up test document
        test_collection.delete_one({"_id": result.inserted_id})
        print("🧹 Test document cleaned up")
        
        # Show cluster info
        server_info = client.server_info()
        print(f"\n📊 MongoDB Server Info:")
        print(f"   Version: {server_info.get('version', 'Unknown')}")
        print(f"   Connection: MongoDB Atlas")
        
        client.close()
        print("\n🎉 MongoDB Atlas connection test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Check if your IP is whitelisted in MongoDB Atlas")
        print("   2. Verify username and password are correct")
        print("   3. Ensure cluster is running and accessible")
        print("   4. Check if network allows MongoDB connections (port 27017)")
        return False

def main():
    """Main function"""
    print("AI Export Prediction System - MongoDB Connection Test")
    print("Version 1.0.0\n")
    
    success = test_mongodb_connection()
    
    if success:
        print("\n🚀 Ready to start the application!")
        print("   Run: python run.py")
    else:
        print("\n🔧 Fix the connection issues before starting the application.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)