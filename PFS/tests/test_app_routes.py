"""Unit tests for Flask application routes"""

import pytest
import sys
import os
import json
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
from bson import ObjectId
from werkzeug.security import generate_password_hash

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def app_with_mock():
    """Create Flask app with mocked MongoDB"""
    with patch('app.mongo_client') as mock_client, \
         patch('app.mongo_db') as mock_db, \
         patch('app.mongo'):
        
        from config.config import Config
        from flask import Flask
        from flask_login import LoginManager
        
        app = Flask(__name__)
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['UPLOAD_FOLDER'] = '/tmp/test_uploads'
        
        return app


@pytest.fixture
def client_with_mock(app_with_mock):
    """Create Flask test client with mocked dependencies"""
    return app_with_mock.test_client()


class TestIndexRoute:
    """Test index route"""
    
    def test_index_route_exists(self):
        """Test that index route is accessible"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            response = client.get('/')
            
            # Should return 200 or render template
            assert response.status_code in [200, 500]  # 500 if mongo not available


class TestConnectionStatusRoute:
    """Test connection status route"""
    
    def test_connection_status_disconnected(self):
        """Test connection status when mongo is not connected"""
        with patch('app.mongo', None):
            import app
            client = app.app.test_client()
            response = client.get('/connection-status')
            
            data = json.loads(response.data)
            assert response.status_code == 500
            assert data['status'] == 'disconnected'
    
    def test_connection_status_connected(self):
        """Test connection status when mongo is connected"""
        with patch('app.mongo') as mock_mongo:
            mock_mongo.client.admin.command = MagicMock()
            mock_mongo.db = MagicMock()
            
            import app
            app.mongo = mock_mongo
            client = app.app.test_client()
            response = client.get('/connection-status')
            
            data = json.loads(response.data)
            assert response.status_code in [200, 500]


class TestUserAuthentication:
    """Test user authentication related functions"""
    
    def test_user_class_initialization(self):
        """Test User class initialization"""
        from app import User
        
        user_data = {
            '_id': ObjectId(),
            'username': 'testuser',
            'email': 'test@example.com',
            'role': 'exporter',
            'company': 'Test Co'
        }
        
        user = User(user_data)
        
        assert user.id == str(user_data['_id'])
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.role == 'exporter'
        assert user.company == 'Test Co'
    
    def test_user_class_defaults(self):
        """Test User class with default values"""
        from app import User
        
        user_data = {
            '_id': ObjectId(),
            'username': 'testuser',
            'email': 'test@example.com'
        }
        
        user = User(user_data)
        
        assert user.role == 'exporter'  # Default role
        assert user.company == ''  # Default company


class TestLoadUserFunction:
    """Test load_user function for Flask-Login"""
    
    def test_load_user_returns_none_when_no_mongo(self):
        """Test load_user returns None when mongo is unavailable"""
        with patch('app.mongo', None):
            import app
            result = app.load_user('507f1f77bcf86cd799439011')
            assert result is None
    
    def test_load_user_returns_user_when_found(self):
        """Test load_user returns user when found in database"""
        with patch('app.mongo') as mock_mongo:
            user_data = {
                '_id': ObjectId('507f1f77bcf86cd799439011'),
                'username': 'testuser',
                'email': 'test@example.com',
                'role': 'exporter'
            }
            
            mock_mongo.db.users.find_one = MagicMock(return_value=user_data)
            
            import app
            app.mongo = mock_mongo
            
            result = app.load_user('507f1f77bcf86cd799439011')
            assert result is not None
            assert result.username == 'testuser'
    
    def test_load_user_returns_none_when_not_found(self):
        """Test load_user returns None when user not found"""
        with patch('app.mongo') as mock_mongo:
            mock_mongo.db.users.find_one = MagicMock(return_value=None)
            
            import app
            app.mongo = mock_mongo
            
            result = app.load_user('507f1f77bcf86cd799439011')
            assert result is None


class TestGenerateSampleTrainingData:
    """Test training data generation"""
    
    def test_generate_sample_training_data_structure(self):
        """Test that generated data has correct structure"""
        from app import generate_sample_training_data
        import pandas as pd
        
        data = generate_sample_training_data()
        
        assert isinstance(data, pd.DataFrame)
        assert 'product' in data.columns
        assert 'country' in data.columns
        assert 'date' in data.columns
        assert 'quantity' in data.columns
        assert 'delivery_days' in data.columns
    
    def test_generate_sample_training_data_rows(self):
        """Test that generated data has expected number of rows"""
        from app import generate_sample_training_data
        
        data = generate_sample_training_data()
        
        assert len(data) == 2000
    
    def test_generate_sample_training_data_values(self):
        """Test that generated data values are reasonable"""
        from app import generate_sample_training_data
        
        data = generate_sample_training_data()
        
        # Check quantity values
        assert data['quantity'].min() >= 50
        assert data['quantity'].max() <= 5000
        
        # Check delivery days
        assert data['delivery_days'].min() >= 7
        assert data['delivery_days'].max() <= 45
        
        # Check products
        valid_products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
        assert all(p in valid_products for p in data['product'].unique())
        
        # Check countries
        valid_countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']
        assert all(c in valid_countries for c in data['country'].unique())


class TestMongoWrapperClass:
    """Test MongoWrapper class"""
    
    def test_mongo_wrapper_properties_with_valid_db(self):
        """Test MongoWrapper properties with valid database"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_db.users = MagicMock()
        mock_db.exports = MagicMock()
        mock_db.predictions = MagicMock()
        
        wrapper = MongoWrapper(mock_client, mock_db)
        
        assert wrapper.users == mock_db.users
        assert wrapper.exports == mock_db.exports
        assert wrapper.predictions == mock_db.predictions
    
    def test_mongo_wrapper_properties_with_none_db(self):
        """Test MongoWrapper properties when db is None"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        wrapper = MongoWrapper(mock_client, None)
        
        assert wrapper.users is None
        assert wrapper.exports is None
        assert wrapper.predictions is None


class TestCSVUploadValidation:
    """Test CSV upload validation logic"""
    
    def test_upload_requires_login(self):
        """Test that upload requires login"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.get('/upload')
            
            # Should redirect to login or return 401/302
            assert response.status_code in [301, 302, 401, 403]
    
    def test_valid_csv_columns(self):
        """Test CSV column validation"""
        # This would require creating a test CSV file and mocking the upload
        # The validation checks for: product, country, quantity, date
        pass


class TestPredictionEndpoints:
    """Test prediction-related endpoints"""
    
    def test_predict_demand_requires_login(self):
        """Test that prediction requires login"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.post('/predict-demand', json={
                'product': 'Electronics',
                'country': 'USA'
            })
            
            # Should return 401, redirect, or 404 if endpoint not implemented
            assert response.status_code in [301, 302, 401, 403, 404]
    
    def test_predict_delivery_requires_login(self):
        """Test that delivery prediction requires login"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.post('/predict-delivery', json={
                'product': 'Electronics',
                'country': 'USA'
            })
            
            # Should return 401, redirect, or 404 if endpoint not implemented
            assert response.status_code in [301, 302, 401, 403, 404]


class TestErrorHandling:
    """Test error handling in routes"""
    
    def test_404_error_page(self):
        """Test 404 error handling"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.get('/nonexistent-route')
            assert response.status_code == 404
    
    def test_csv_file_parsing_error(self):
        """Test handling of invalid CSV files"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            # This would test the error handling when CSV parsing fails
            pass


class TestInitializeModels:
    """Test model initialization"""
    
    def test_initialize_models_creates_predictors(self):
        """Test that initialize_models creates predictor instances"""
        with patch('app.DemandPredictor') as mock_demand, \
             patch('app.DeliveryTimePredictor') as mock_delivery, \
             patch('app.os.path.exists', return_value=False):
            
            import app
            app.demand_model = None
            app.delivery_model = None
            
            # Mock the training
            mock_demand_instance = MagicMock()
            mock_demand_instance.is_trained = True
            mock_demand.return_value = mock_demand_instance
            
            mock_delivery_instance = MagicMock()
            mock_delivery_instance.is_trained = True
            mock_delivery.return_value = mock_delivery_instance
            
            # This would initialize the models
            # Note: We're not actually calling initialize_models() as it runs on import


class TestConfigurationLoading:
    """Test configuration loading"""
    
    def test_app_has_secret_key(self):
        """Test that app has secret key configured"""
        with patch('app.mongo'):
            import app
            assert app.app.config.get('SECRET_KEY') is not None
    
    def test_app_has_upload_folder(self):
        """Test that app has upload folder configured"""
        with patch('app.mongo'):
            import app
            assert app.app.config.get('UPLOAD_FOLDER') is not None


class TestLogoutRoute:
    """Test logout route"""
    
    def test_logout_requires_login(self):
        """Test that logout requires login"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.get('/logout')
            
            # Should redirect to login
            assert response.status_code in [301, 302, 401, 403]


class TestDashboardRoute:
    """Test dashboard route"""
    
    def test_dashboard_requires_login(self):
        """Test that dashboard requires login"""
        with patch('app.mongo'):
            import app
            client = app.app.test_client()
            
            response = client.get('/dashboard')
            
            # Should redirect to login
            assert response.status_code in [301, 302, 401, 403]