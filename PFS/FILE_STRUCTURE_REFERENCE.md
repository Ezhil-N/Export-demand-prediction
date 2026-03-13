# Complete File Structure Reference

## 📦 Project Root Directory Map

```
PFS expo1/
│
├── 📄 Main Application Files
│   ├── app.py                          # Main Flask application (590 lines)
│   ├── run.py                          # Application launcher
│   ├── startup.py                      # Startup initialization
│   ├── setup.py                        # Package setup configuration
│   │
│   ├── requirements.txt                # Python dependencies (17 packages)
│   ├── pytest.ini                      # Pytest configuration
│   ├── .env                            # Environment variables (local)
│   ├── .env.example                    # Environment template
│   │
│   └── sample_data.csv                 # Sample CSV for testing
│
├── 📁 app/ [Not present - Using app.py directly]
│
├── 🤖 models/                          # Machine Learning Models
│   ├── __init__.py                     # Package init
│   ├── demand_predictor.py             # Demand prediction model (283 lines)
│   │   └── Class: DemandPredictor
│   │       ├── __init__()              # Initialize RandomForest
│   │       ├── prepare_features()      # Feature engineering
│   │       ├── train()                 # Train model
│   │       ├── predict()               # Single prediction
│   │       ├── predict_trend()         # Trend forecasting
│   │       ├── save_model()            # Model persistence
│   │       └── load_model()            # Load saved model
│   │
│   ├── delivery_predictor.py           # Delivery time model (362 lines)
│   │   └── Class: DeliveryTimePredictor
│   │       ├── __init__()              # Initialize RandomForest
│   │       ├── prepare_features()      # Feature engineering
│   │       ├── train()                 # Train model
│   │       ├── predict()               # Single prediction
│   │       ├── predict_seasonal_trends() # Seasonal forecasting
│   │       ├── get_country_rankings()  # Country rankings
│   │       ├── save_model()            # Model persistence
│   │       ├── load_model()            # Load saved model
│   │       └── _get_season()           # Helper function
│   │
│   ├── demand_model.pkl                # Serialized demand model
│   └── delivery_model.pkl              # Serialized delivery model
│
├── ⚙️ config/                          # Configuration
│   ├── __init__.py                     # Package init
│   └── config.py                       # Configuration classes (31 lines)
│       ├── Class: Config               # Base configuration
│       │   ├── SECRET_KEY              # Flask session key
│       │   ├── MONGO_URI               # Database connection
│       │   ├── UPLOAD_FOLDER           # Upload directory
│       │   ├── MAX_CONTENT_LENGTH      # Max file size
│       │   └── debug_config()          # Debug helper
│       │
│       ├── Class: DevelopmentConfig    # Development settings
│       └── Class: ProductionConfig     # Production settings
│
├── 🧪 tests/                           # Test Suite
│   ├── __init__.py                     # Package init
│   ├── conftest.py                     # Pytest fixtures (128 lines)
│   │   ├── sample_training_data()      # Fixture: ML training data
│   │   ├── sample_prediction_data()    # Fixture: Single prediction
│   │   ├── flask_app()                 # Fixture: Test Flask app
│   │   ├── client()                    # Fixture: Test client
│   │   ├── mock_mongo()                # Fixture: Mocked DB
│   │   ├── mock_user_data()            # Fixture: Sample user
│   │   ├── mock_export_data()          # Fixture: Sample export
│   │   └── mock_prediction_data()      # Fixture: Sample prediction
│   │
│   ├── test_app_routes.py              # Route tests
│   │   ├── TestIndexRoute
│   │   ├── TestConnectionStatusRoute
│   │   ├── TestLoginRoute
│   │   ├── TestRegisterRoute
│   │   └── [More test classes...]
│   │
│   ├── test_demand_predictor.py        # Demand model tests
│   │   ├── TestDemandPredictorInit
│   │   ├── TestDemandPredictorFeaturePreparation
│   │   ├── TestDemandPredictorTraining
│   │   ├── TestDemandPredictorPrediction
│   │   └── TestDemandPredictorTrendForecasting
│   │
│   ├── test_delivery_predictor.py      # Delivery model tests
│   │   ├── TestDeliveryPredictorInit
│   │   ├── TestDeliveryPredictorFeaturePreparation
│   │   ├── TestDeliveryPredictorTraining
│   │   ├── TestDeliveryPredictorPrediction
│   │   ├── TestDeliveryPredictorSeasonalTrends
│   │   └── TestDeliveryPredictorCountryRankings
│   │
│   ├── test_authentication_and_uploads.py # Auth & upload tests
│   │
│   ├── test_config.py                  # Configuration tests
│   ├── test_model_integration.py       # Model integration tests
│   ├── test_utilities.py               # Utility function tests
│   │
│   ├── pytest.log                      # Test execution log
│   ├── README.md                       # Test documentation
│   └── QUICK_START.md                  # Quick test guide
│
├── 📄 templates/                       # HTML Templates (21 files)
│   │
│   ├── Basic Templates
│   │   ├── base.html                   # Base template
│   │   ├── index.html                  # Home page
│   │   ├── login.html                  # Login form
│   │   ├── register.html               # Registration form
│   │   ├── dashboard.html              # User dashboard
│   │   ├── upload.html                 # Upload interface
│   │   ├── predictions.html            # Predictions display
│   │   └── admin.html                  # Admin panel
│   │
│   ├── Enhanced Templates
│   │   ├── enhanced-base.html
│   │   ├── enhanced-index.html
│   │   ├── enhanced-login.html
│   │   ├── enhanced-register.html
│   │   ├── enhanced-dashboard.html
│   │   ├── enhanced-upload.html
│   │   └── enhanced-predictions.html
│   │
│   └── Clean-Enhanced Templates (Latest)
│       ├── clean-enhanced-base.html
│       ├── clean-enhanced-index.html
│       ├── clean-enhanced-login.html
│       ├── clean-enhanced-register.html
│       └── clean-enhanced-dashboard.html
│
├── 🎨 static/                          # Static Assets
│   ├── css/
│   │   ├── style.css                   # Basic styling
│   │   └── enhanced-style.css          # Modern styling
│   │
│   └── js/
│       ├── app.js                      # Main application JS
│       └── prediction-enhancements.js  # Chart.js integration
│
├── 📤 uploads/                         # User uploaded files
│   └── [CSV files uploaded by users]
│
├── 📊 data/                            # Data storage
│   └── [Processed and sample data]
│
├── 📝 logs/                            # Application logs
│   ├── app.log                         # Runtime logs
│   └── [Other log files]
│
├── 🐍 venv/                            # Python virtual environment
│   └── [Dependencies installed here]
│
├── .pytest_cache/                      # Pytest cache
│
├── .zencoder/                          # Zencoder configuration
│   └── rules/
│       └── repo.md                     # Project documentation
│
├── 📚 Documentation Files
│   ├── README.md                       # Main project README
│   ├── STARTUP_GUIDE.md                # Setup guide
│   ├── QUICK_REFERENCE_GUIDE.md        # Quick reference
│   ├── TESTS_SUMMARY.md                # Test documentation
│   ├── PROJECT_COMPREHENSIVE_ANALYSIS.md  # Full analysis
│   ├── DETAILED_COMPONENT_ANALYSIS.md     # Component details
│   ├── FILE_STRUCTURE_REFERENCE.md        # This file
│   ├── ANALYSIS_COMPLETE.md            # Analysis completion notes
│   ├── ML_INTEGRATION_ANALYSIS.md      # ML integration details
│   ├── PROJECT_STRUCTURE_ANALYSIS.md   # Project structure
│   ├── COMPREHENSIVE_TEST_SUITE_SUMMARY.md
│   ├── CHART_TESTING_GUIDE.md
│   ├── CHART_FIX_SUMMARY.md
│   ├── QUICK_START.md
│   └── [Various other documentation files]
│
└── __pycache__/                        # Python cache directory
```

---

## 🔑 Critical Files by Function

### Authentication & Configuration
```
Priority: HIGH
app.py (lines 199-220)      → User class and login_manager setup
config/config.py            → Configuration management
models/demand_predictor.py  → ML for demand
models/delivery_predictor.py→ ML for delivery
```

### Database
```
Priority: HIGH
app.py (lines 88-113)       → MongoWrapper class
app.py (lines 29-87)        → MongoDB connection setup
tests/conftest.py           → Mock database fixtures
```

### Routes
```
Priority: HIGH
app.py (lines 223-590)      → All Flask routes
  - GET  / (index)
  - GET/POST /login
  - GET/POST /register
  - GET /logout
  - GET /dashboard
  - GET/POST /upload
  - GET/POST /predict
  - GET /connection-status
```

### Frontend
```
Priority: MEDIUM
templates/clean-enhanced-*.html  → Main UI templates
static/css/enhanced-style.css   → Styling
static/js/app.js                → Form handling
static/js/prediction-enhancements.js → Charts
```

### Testing
```
Priority: MEDIUM
tests/conftest.py                   → Test fixtures
tests/test_demand_predictor.py     → Model tests
tests/test_delivery_predictor.py   → Model tests
tests/test_app_routes.py           → Route tests
```

---

## 📊 File Statistics

### By Type
```
Python Files:     15 files (~2000 lines total)
  - app.py:       590 lines
  - Models:       ~600 lines combined
  - Config:       31 lines
  - Tests:        ~1500 lines
  - Utils:        Various

HTML Templates:   21 files
CSS Files:        2 files (~2000 lines)
JavaScript:       2 files (~400 lines)
Config Files:     6 files (.env, pytest.ini, etc.)
```

### By Size
```
Largest Files:
  1. app.py (590 lines)
  2. delivery_predictor.py (362 lines)
  3. demand_predictor.py (283 lines)
  4. enhanced-style.css (~2000 lines)
  5. test_app_routes.py (~300 lines)
```

---

## 🔄 Data Flow Through Files

### User Registration
```
1. User visits /register (templates/clean-enhanced-register.html)
2. Submits form via POST to app.py:register()
3. Validation → Hash password with werkzeug
4. Insert into MongoDB via app.py:mongo.users
5. Redirect to login (templates/clean-enhanced-login.html)
```

### ML Prediction Pipeline
```
1. CSV uploaded via templates/enhanced-upload.html
2. POST /upload calls app.py:upload_data()
3. Read CSV with pandas
4. For each row:
   a. models/demand_predictor.py:predict()
   b. models/delivery_predictor.py:predict()
5. Store results in MongoDB (predictions collection)
6. Display via templates/clean-enhanced-dashboard.html
7. Chart rendering with static/js/prediction-enhancements.js
```

### Configuration Loading
```
1. .env file loaded by python-dotenv
2. config/config.py:Config class reads .env
3. app.py:app.config.from_object(Config)
4. All routes access config via app.config
```

---

## 🎯 Module Dependencies

### app.py imports from:
```
✓ config.config (Config)
✓ models.demand_predictor (DemandPredictor)
✓ models.delivery_predictor (DeliveryTimePredictor)
✓ pymongo, flask, werkzeug (external)
```

### models/demand_predictor.py imports from:
```
✓ pandas, numpy, scikit-learn
✓ joblib (model serialization)
✓ datetime (temporal features)
```

### models/delivery_predictor.py imports from:
```
✓ pandas, numpy, scikit-learn
✓ joblib (model serialization)
✓ datetime (temporal features)
```

### tests/* import from:
```
✓ app.py (Flask app and routes)
✓ models/* (ML models)
✓ config/config.py (Configuration)
✓ pytest, unittest.mock (testing)
```

---

## 🔐 Security-Critical Files

```
Priority: CRITICAL
│
├── .env                    # Contains MONGO_URI and SECRET_KEY
│   ⚠️  NEVER commit to git
│
├── config/config.py        # Loads sensitive config
│   ⚠️  Validate all values
│
├── app.py (lines 199-320)  # Authentication logic
│   ⚠️  Password hashing and verification
│
└── models/                 # Serialized .pkl files
    ⚠️  May contain sensitive model data
```

---

## 🧪 Testing File Organization

```
conftest.py (fixtures)
    ↓
test_*.py files (test classes)
    ├── test_app_routes.py       → Route testing
    ├── test_demand_predictor.py → Model 1 testing
    ├── test_delivery_predictor.py → Model 2 testing
    ├── test_authentication_and_uploads.py → Auth/upload testing
    ├── test_config.py           → Config testing
    ├── test_model_integration.py → Integration testing
    └── test_utilities.py        → Utility testing
```

### Running Tests
```bash
# All tests
pytest tests/

# Specific test file
pytest tests/test_demand_predictor.py

# With markers
pytest -m unit              # Only unit tests
pytest -m integration       # Only integration tests
pytest -m requires_mongo    # Only MongoDB-dependent tests

# Verbose output
pytest -v

# Show test names
pytest --collect-only
```

---

## 📋 Environment Variables

Located in: `.env` (create from `.env.example`)

```
# REQUIRED
MONGO_URI=mongodb+srv://[user]:[pass]@[cluster].mongodb.net/export_prediction_db
SECRET_KEY=your-secret-key-change-this

# OPTIONAL (with defaults)
FLASK_ENV=development
FLASK_DEBUG=True
MAX_CONTENT_LENGTH=16777216
LOG_LEVEL=INFO
```

---

## 🚀 Startup Sequence

```
1. python app.py (or python run.py)
   ↓
2. Load configuration
   ├── Read .env file
   ├── Set Flask config
   └── Print debug info
   ↓
3. Connect to MongoDB
   ├── Create MongoClient
   ├── Test connection (ping)
   ├── Create collections if needed
   └── Create MongoWrapper
   ↓
4. Initialize ML Models
   ├── Create DemandPredictor()
   ├── Create DeliveryTimePredictor()
   ├── Try to load saved models
   ├── If not found: train with sample data
   └── Models ready for predictions
   ↓
5. Setup Flask-Login
   ├── Create LoginManager
   ├── Set login view
   ├── Register user_loader callback
   └── Ready for authentication
   ↓
6. Register Routes
   ├── Index route
   ├── Auth routes (login, register, logout)
   ├── Protected routes (dashboard, upload, predict)
   └── API routes
   ↓
7. Start Flask development server
   └── Listen on localhost:5000
```

---

## 📦 Dependency Graph

```
Flask Application (app.py)
    ├── Flask (web framework)
    ├── Flask-Login (authentication)
    ├── PyMongo (database)
    ├── Werkzeug (utilities)
    │
    ├── ML Models
    │   ├── DemandPredictor (models/demand_predictor.py)
    │   │   ├── scikit-learn (RandomForest)
    │   │   ├── pandas (DataFrames)
    │   │   ├── numpy (arrays)
    │   │   └── joblib (serialization)
    │   │
    │   └── DeliveryTimePredictor (models/delivery_predictor.py)
    │       ├── scikit-learn (RandomForest)
    │       ├── pandas (DataFrames)
    │       ├── numpy (arrays)
    │       └── joblib (serialization)
    │
    └── Configuration (config/config.py)
        └── python-dotenv (environment loading)

Frontend
    ├── HTML Templates (templates/*.html)
    ├── CSS (static/css/)
    └── JavaScript (static/js/)

Testing
    ├── pytest (testing framework)
    ├── unittest.mock (mocking)
    └── [Test files]
```

---

## ✅ Verification Checklist

When reviewing the project:

- [ ] MongoDB connection string is valid (.env)
- [ ] All required packages installed (requirements.txt)
- [ ] Models are trained or .pkl files exist
- [ ] Upload folder exists and is writable
- [ ] Tests run successfully (pytest)
- [ ] Templates use correct file names
- [ ] Static files are properly linked
- [ ] Configuration class is used consistently
- [ ] Secret key is changed for production
- [ ] No hardcoded credentials in code
