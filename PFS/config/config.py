import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-this-in-production'
    MONGO_URI = os.environ.get('MONGO_URI') or 'mongodb://localhost:27017/export_prediction_db'
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Debug: Print loaded configuration
    @classmethod
    def debug_config(cls):
        print(f"Config Debug:")
        print(f"   SECRET_KEY: {'Set' if cls.SECRET_KEY else 'Not set'}")
        print(f"   MONGO_URI: {cls.MONGO_URI[:50] + '...' if cls.MONGO_URI else 'Not set'}")
        print(f"   UPLOAD_FOLDER: {cls.UPLOAD_FOLDER}")
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
    
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}