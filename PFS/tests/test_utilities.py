"""Unit tests for utility functions and helpers"""

import pytest
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from bson import ObjectId

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestMongoWrapperClass:
    """Test MongoWrapper class from app.py"""
    
    def test_mongo_wrapper_init(self):
        """Test MongoWrapper initialization"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        mock_db = MagicMock()
        
        wrapper = MongoWrapper(mock_client, mock_db)
        
        assert wrapper.client == mock_client
        assert wrapper.db == mock_db
    
    def test_mongo_wrapper_users_property(self):
        """Test users property"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_users = MagicMock()
        mock_db.users = mock_users
        
        wrapper = MongoWrapper(mock_client, mock_db)
        
        assert wrapper.users == mock_users
    
    def test_mongo_wrapper_exports_property(self):
        """Test exports property"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_exports = MagicMock()
        mock_db.exports = mock_exports
        
        wrapper = MongoWrapper(mock_client, mock_db)
        
        assert wrapper.exports == mock_exports
    
    def test_mongo_wrapper_predictions_property(self):
        """Test predictions property"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_predictions = MagicMock()
        mock_db.predictions = mock_predictions
        
        wrapper = MongoWrapper(mock_client, mock_db)
        
        assert wrapper.predictions == mock_predictions
    
    def test_mongo_wrapper_returns_none_when_db_is_none(self):
        """Test that wrapper returns None when db is None"""
        from app import MongoWrapper
        
        mock_client = MagicMock()
        wrapper = MongoWrapper(mock_client, None)
        
        assert wrapper.users is None
        assert wrapper.exports is None
        assert wrapper.predictions is None


class TestUserClass:
    """Test User class from app.py"""
    
    def test_user_init_with_all_fields(self):
        """Test User initialization with all fields"""
        from app import User
        
        user_id = ObjectId()
        user_data = {
            '_id': user_id,
            'username': 'testuser',
            'email': 'test@example.com',
            'role': 'exporter',
            'company': 'Test Company'
        }
        
        user = User(user_data)
        
        assert user.id == str(user_id)
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.role == 'exporter'
        assert user.company == 'Test Company'
    
    def test_user_init_with_minimal_fields(self):
        """Test User initialization with minimal fields"""
        from app import User
        
        user_id = ObjectId()
        user_data = {
            '_id': user_id,
            'username': 'testuser',
            'email': 'test@example.com'
        }
        
        user = User(user_data)
        
        assert user.id == str(user_id)
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.role == 'exporter'  # Default
        assert user.company == ''  # Default
    
    def test_user_is_usermixin(self):
        """Test that User is a UserMixin"""
        from app import User
        from flask_login import UserMixin
        
        user_data = {
            '_id': ObjectId(),
            'username': 'testuser',
            'email': 'test@example.com'
        }
        
        user = User(user_data)
        
        assert isinstance(user, UserMixin)
    
    def test_user_id_is_string(self):
        """Test that user id is converted to string"""
        from app import User
        
        user_id = ObjectId()
        user_data = {
            '_id': user_id,
            'username': 'testuser',
            'email': 'test@example.com'
        }
        
        user = User(user_data)
        
        assert isinstance(user.id, str)


class TestDataFrameUtils:
    """Test DataFrame utility functions"""
    
    def test_dataframe_column_validation(self):
        """Test DataFrame column validation"""
        df = pd.DataFrame({
            'product': ['Electronics'],
            'country': ['USA'],
            'quantity': [100],
            'date': [datetime.now()]
        })
        
        required_columns = ['product', 'country', 'quantity', 'date']
        
        for col in required_columns:
            assert col in df.columns
    
    def test_dataframe_date_parsing(self):
        """Test DataFrame date parsing"""
        df = pd.DataFrame({
            'date': ['2024-01-15', '2024-02-15']
        })
        
        df['date'] = pd.to_datetime(df['date'])
        
        assert df['date'].dtype == 'datetime64[ns]'
    
    def test_dataframe_numeric_columns(self):
        """Test numeric column conversion"""
        df = pd.DataFrame({
            'quantity': ['100', '200'],
            'delivery_days': ['15', '20']
        })
        
        df['quantity'] = pd.to_numeric(df['quantity'])
        df['delivery_days'] = pd.to_numeric(df['delivery_days'])
        
        assert df['quantity'].dtype in [np.int64, np.float64]
        assert df['delivery_days'].dtype in [np.int64, np.float64]


class TestObjectIdHandling:
    """Test ObjectId handling"""
    
    def test_objectid_creation(self):
        """Test ObjectId creation"""
        obj_id = ObjectId()
        
        assert obj_id is not None
        assert isinstance(obj_id, ObjectId)
    
    def test_objectid_string_conversion(self):
        """Test ObjectId to string conversion"""
        obj_id = ObjectId()
        obj_id_str = str(obj_id)
        
        assert isinstance(obj_id_str, str)
        assert len(obj_id_str) == 24  # ObjectId string length
    
    def test_objectid_from_string(self):
        """Test ObjectId creation from string"""
        obj_id_str = '507f1f77bcf86cd799439011'
        obj_id = ObjectId(obj_id_str)
        
        assert isinstance(obj_id, ObjectId)
        assert str(obj_id) == obj_id_str


class TestPasswordHashing:
    """Test password hashing functions"""
    
    def test_generate_password_hash(self):
        """Test password hashing"""
        from werkzeug.security import generate_password_hash
        
        password = 'test_password_123'
        hashed = generate_password_hash(password)
        
        assert hashed is not None
        assert hashed != password
        assert isinstance(hashed, str)
    
    def test_check_password_hash(self):
        """Test password hash verification"""
        from werkzeug.security import generate_password_hash, check_password_hash
        
        password = 'test_password_123'
        hashed = generate_password_hash(password)
        
        assert check_password_hash(hashed, password) is True
    
    def test_check_password_hash_fails_wrong_password(self):
        """Test password hash verification fails with wrong password"""
        from werkzeug.security import generate_password_hash, check_password_hash
        
        password = 'test_password_123'
        hashed = generate_password_hash(password)
        
        assert check_password_hash(hashed, 'wrong_password') is False


class TestSecureFilename:
    """Test secure filename handling"""
    
    def test_secure_filename_basic(self):
        """Test basic filename securing"""
        from werkzeug.utils import secure_filename
        
        filename = 'test_file.csv'
        secured = secure_filename(filename)
        
        assert secured == 'test_file.csv'
    
    def test_secure_filename_removes_path(self):
        """Test that secure_filename removes path components"""
        from werkzeug.utils import secure_filename
        
        filename = '../../../etc/passwd'
        secured = secure_filename(filename)
        
        assert '/' not in secured
        assert '..' not in secured
    
    def test_secure_filename_removes_special_chars(self):
        """Test that secure_filename removes special characters"""
        from werkzeug.utils import secure_filename
        
        filename = 'test<file>name|.csv'
        secured = secure_filename(filename)
        
        assert '<' not in secured
        assert '>' not in secured
        assert '|' not in secured


class TestDatetimeOperations:
    """Test datetime operations"""
    
    def test_datetime_now(self):
        """Test datetime.now()"""
        now = datetime.now()
        
        assert isinstance(now, datetime)
    
    def test_timedelta_addition(self):
        """Test adding timedelta to datetime"""
        start = datetime(2024, 1, 1)
        delta = timedelta(days=30)
        end = start + delta
        
        assert end == datetime(2024, 1, 31)
    
    def test_datetime_strftime(self):
        """Test datetime string formatting"""
        dt = datetime(2024, 1, 15, 10, 30, 45)
        formatted = dt.strftime('%Y-%m-%d')
        
        assert formatted == '2024-01-15'
    
    def test_datetime_weekday(self):
        """Test datetime weekday calculation"""
        monday = datetime(2024, 1, 1)  # Jan 1, 2024 is Monday
        
        assert monday.weekday() == 0  # Monday is 0


class TestNumpyOperations:
    """Test NumPy operations"""
    
    def test_random_choice(self):
        """Test random choice from array"""
        options = ['Electronics', 'Textiles', 'Machinery']
        np.random.seed(42)
        
        choice = np.random.choice(options)
        
        assert choice in options
    
    def test_random_randint(self):
        """Test random integer generation"""
        np.random.seed(42)
        
        rand_int = np.random.randint(1, 100)
        
        assert 1 <= rand_int < 100
    
    def test_random_seed_reproducibility(self):
        """Test that seeding produces reproducible results"""
        np.random.seed(42)
        first_set = np.random.randint(1, 100, 5)
        
        np.random.seed(42)
        second_set = np.random.randint(1, 100, 5)
        
        assert np.array_equal(first_set, second_set)


class TestJSONOperations:
    """Test JSON operations"""
    
    def test_json_dumps_dict(self):
        """Test JSON encoding of dictionary"""
        import json
        
        data = {'key': 'value', 'number': 123}
        json_str = json.dumps(data)
        
        assert isinstance(json_str, str)
        assert 'key' in json_str
    
    def test_json_loads_string(self):
        """Test JSON decoding from string"""
        import json
        
        json_str = '{"key": "value", "number": 123}'
        data = json.loads(json_str)
        
        assert isinstance(data, dict)
        assert data['key'] == 'value'
        assert data['number'] == 123
    
    def test_json_datetime_serialization(self):
        """Test JSON serialization with custom encoder"""
        import json
        
        class DateTimeEncoder(json.JSONEncoder):
            def default(self, obj):
                if isinstance(obj, datetime):
                    return obj.isoformat()
                return super().default(obj)
        
        data = {'timestamp': datetime(2024, 1, 1, 12, 0, 0)}
        json_str = json.dumps(data, cls=DateTimeEncoder)
        
        assert '2024-01-01' in json_str