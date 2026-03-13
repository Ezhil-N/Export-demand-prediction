"""Pytest configuration and fixtures for PFS Export Prediction System tests"""

import sys
import os
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def sample_training_data():
    """Generate sample training data for ML models"""
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']
    
    data = []
    for _ in range(500):  # Reduced to 500 for faster tests
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))
        quantity = np.random.randint(50, 5000)
        delivery_days = np.random.randint(7, 45)
        
        data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity,
            'delivery_days': delivery_days
        })
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_prediction_data():
    """Generate single row prediction data"""
    return pd.DataFrame({
        'product': ['Electronics'],
        'country': ['USA'],
        'date': [datetime.now()],
        'quantity': [1000],
        'delivery_days': [15]
    })


@pytest.fixture
def flask_app():
    """Create Flask test app"""
    from config.config import Config
    from flask import Flask
    
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['UPLOAD_FOLDER'] = '/tmp/test_uploads'
    
    return app


@pytest.fixture
def client(flask_app):
    """Create Flask test client"""
    return flask_app.test_client()


@pytest.fixture
def mock_mongo():
    """Create mock MongoDB connection"""
    mock_db = MagicMock()
    mock_users = MagicMock()
    mock_exports = MagicMock()
    mock_predictions = MagicMock()
    
    mock_db.users = mock_users
    mock_db.exports = mock_exports
    mock_db.predictions = mock_predictions
    
    return mock_db


@pytest.fixture
def mock_user_data():
    """Sample user data"""
    return {
        '_id': '507f1f77bcf86cd799439011',
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'hashed_password_here',
        'company': 'Test Company',
        'role': 'exporter',
        'created_at': datetime.utcnow()
    }


@pytest.fixture
def mock_export_data():
    """Sample export data"""
    return {
        '_id': '607f1f77bcf86cd799439012',
        'user_id': '507f1f77bcf86cd799439011',
        'filename': 'sample_data.csv',
        'upload_date': datetime.utcnow(),
        'rows_count': 100,
        'status': 'processed'
    }


@pytest.fixture
def mock_prediction_data():
    """Sample prediction data"""
    return {
        '_id': '707f1f77bcf86cd799439013',
        'user_id': '507f1f77bcf86cd799439011',
        'product': 'Electronics',
        'country': 'USA',
        'predicted_demand': 2500,
        'predicted_delivery_days': 18,
        'confidence': 0.85,
        'created_at': datetime.utcnow()
    }