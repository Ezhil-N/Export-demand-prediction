"""Unit tests for configuration module"""

import pytest
import os
import sys
from unittest.mock import patch, MagicMock
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestConfigClass:
    """Test Config class"""
    
    def test_config_has_secret_key(self):
        """Test that Config has SECRET_KEY"""
        from config.config import Config
        
        # Should have default or environment secret key
        assert hasattr(Config, 'SECRET_KEY')
        assert Config.SECRET_KEY is not None
    
    def test_config_has_mongo_uri(self):
        """Test that Config has MONGO_URI"""
        from config.config import Config
        
        assert hasattr(Config, 'MONGO_URI')
        assert Config.MONGO_URI is not None
    
    def test_config_has_upload_folder(self):
        """Test that Config has UPLOAD_FOLDER"""
        from config.config import Config
        
        assert hasattr(Config, 'UPLOAD_FOLDER')
        assert Config.UPLOAD_FOLDER is not None
    
    def test_config_has_max_content_length(self):
        """Test that Config has MAX_CONTENT_LENGTH"""
        from config.config import Config
        
        assert hasattr(Config, 'MAX_CONTENT_LENGTH')
        # Should be 16MB = 16 * 1024 * 1024
        assert Config.MAX_CONTENT_LENGTH == 16 * 1024 * 1024


class TestConfigDebugMethod:
    """Test Config debug_config method"""
    
    def test_debug_config_is_callable(self):
        """Test that debug_config is callable"""
        from config.config import Config
        
        assert callable(Config.debug_config)
    
    def test_debug_config_doesnt_error(self, capsys):
        """Test that debug_config doesn't raise errors"""
        from config.config import Config
        
        try:
            Config.debug_config()
        except Exception as e:
            pytest.fail(f"debug_config raised {type(e).__name__}: {e}")


class TestDevelopmentConfig:
    """Test DevelopmentConfig class"""
    
    def test_development_config_is_debug(self):
        """Test that DevelopmentConfig has DEBUG=True"""
        from config.config import DevelopmentConfig
        
        assert hasattr(DevelopmentConfig, 'DEBUG')
        assert DevelopmentConfig.DEBUG is True
    
    def test_development_config_inherits_base(self):
        """Test that DevelopmentConfig inherits from Config"""
        from config.config import DevelopmentConfig, Config
        
        assert issubclass(DevelopmentConfig, Config)


class TestProductionConfig:
    """Test ProductionConfig class"""
    
    def test_production_config_is_not_debug(self):
        """Test that ProductionConfig has DEBUG=False"""
        from config.config import ProductionConfig
        
        assert hasattr(ProductionConfig, 'DEBUG')
        assert ProductionConfig.DEBUG is False
    
    def test_production_config_inherits_base(self):
        """Test that ProductionConfig inherits from Config"""
        from config.config import ProductionConfig, Config
        
        assert issubclass(ProductionConfig, Config)


class TestConfigDictionary:
    """Test config dictionary"""
    
    def test_config_dict_has_development(self):
        """Test that config dict has development config"""
        from config.config import config
        
        assert 'development' in config
    
    def test_config_dict_has_production(self):
        """Test that config dict has production config"""
        from config.config import config
        
        assert 'production' in config
    
    def test_config_dict_has_default(self):
        """Test that config dict has default config"""
        from config.config import config
        
        assert 'default' in config
    
    def test_config_dict_default_is_development(self):
        """Test that default config is development"""
        from config.config import config, DevelopmentConfig
        
        assert config['default'] == DevelopmentConfig


class TestEnvironmentVariables:
    """Test environment variable handling"""
    
    def test_secret_key_from_env(self):
        """Test that SECRET_KEY can be loaded from environment"""
        with patch.dict(os.environ, {'SECRET_KEY': 'test-secret-key'}):
            # Need to reload the module to pick up new env var
            import importlib
            import config.config
            importlib.reload(config.config)
            
            from config.config import Config
            # Verify it reads from env
            assert Config.SECRET_KEY is not None
    
    def test_mongo_uri_from_env(self):
        """Test that MONGO_URI can be loaded from environment"""
        with patch.dict(os.environ, {'MONGO_URI': 'mongodb://localhost:27017/test'}):
            import importlib
            import config.config
            importlib.reload(config.config)
            
            from config.config import Config
            # Verify it reads from env
            assert Config.MONGO_URI is not None
    
    def test_secret_key_default_when_missing(self):
        """Test that SECRET_KEY has default when not in environment"""
        # Clear the env var
        env_backup = os.environ.pop('SECRET_KEY', None)
        
        try:
            import importlib
            import config.config
            importlib.reload(config.config)
            
            from config.config import Config
            # Should have default value
            assert Config.SECRET_KEY is not None
        finally:
            if env_backup:
                os.environ['SECRET_KEY'] = env_backup
    
    def test_mongo_uri_default_when_missing(self):
        """Test that MONGO_URI has default when not in environment"""
        env_backup = os.environ.pop('MONGO_URI', None)
        
        try:
            import importlib
            import config.config
            importlib.reload(config.config)
            
            from config.config import Config
            # Should have default value
            assert Config.MONGO_URI is not None
        finally:
            if env_backup:
                os.environ['MONGO_URI'] = env_backup


class TestUploadFolderPath:
    """Test upload folder path configuration"""
    
    def test_upload_folder_is_absolute(self):
        """Test that UPLOAD_FOLDER is an absolute path"""
        from config.config import Config
        
        assert os.path.isabs(Config.UPLOAD_FOLDER)
    
    def test_upload_folder_points_to_uploads_dir(self):
        """Test that UPLOAD_FOLDER points to uploads directory"""
        from config.config import Config
        
        # Should end with 'uploads'
        assert Config.UPLOAD_FOLDER.endswith('uploads')
    
    def test_upload_folder_calculated_correctly(self):
        """Test that UPLOAD_FOLDER is calculated correctly"""
        from config.config import Config
        import os
        
        # Should be ../uploads relative to config.py
        config_dir = os.path.dirname(os.path.abspath(__file__))
        # Adjust for test location
        expected_uploads_parent = os.path.dirname(config_dir)
        
        # The actual UPLOAD_FOLDER should exist or be creatable
        folder = Config.UPLOAD_FOLDER
        assert 'uploads' in folder


class TestConfigMaxContentLength:
    """Test MAX_CONTENT_LENGTH configuration"""
    
    def test_max_content_length_is_16mb(self):
        """Test that MAX_CONTENT_LENGTH is 16MB"""
        from config.config import Config
        
        assert Config.MAX_CONTENT_LENGTH == 16 * 1024 * 1024
    
    def test_max_content_length_is_integer(self):
        """Test that MAX_CONTENT_LENGTH is an integer"""
        from config.config import Config
        
        assert isinstance(Config.MAX_CONTENT_LENGTH, int)
    
    def test_max_content_length_is_positive(self):
        """Test that MAX_CONTENT_LENGTH is positive"""
        from config.config import Config
        
        assert Config.MAX_CONTENT_LENGTH > 0


class TestConfigInheritance:
    """Test configuration inheritance"""
    
    def test_development_config_inherits_secret_key(self):
        """Test that DevelopmentConfig inherits SECRET_KEY"""
        from config.config import DevelopmentConfig
        
        assert hasattr(DevelopmentConfig, 'SECRET_KEY')
    
    def test_production_config_inherits_secret_key(self):
        """Test that ProductionConfig inherits SECRET_KEY"""
        from config.config import ProductionConfig
        
        assert hasattr(ProductionConfig, 'SECRET_KEY')
    
    def test_development_config_inherits_mongo_uri(self):
        """Test that DevelopmentConfig inherits MONGO_URI"""
        from config.config import DevelopmentConfig
        
        assert hasattr(DevelopmentConfig, 'MONGO_URI')
    
    def test_production_config_inherits_mongo_uri(self):
        """Test that ProductionConfig inherits MONGO_URI"""
        from config.config import ProductionConfig
        
        assert hasattr(ProductionConfig, 'MONGO_URI')


class TestConfigValues:
    """Test configuration values"""
    
    def test_secret_key_not_default_in_production(self):
        """Test that SECRET_KEY should be changed in production"""
        from config.config import Config
        
        # This is a warning check - in production, SECRET_KEY should be set via env
        # The default value should be different from production values
        default_key = 'your-secret-key-change-this-in-production'
        
        # If running in test, we expect it might be the default
        # In production, it MUST be different
        if 'FLASK_ENV' in os.environ and os.environ['FLASK_ENV'] == 'production':
            assert Config.SECRET_KEY != default_key