# PFS Export Prediction System - Comprehensive Project Analysis

## 📋 Project Overview

**Project Name:** AI-Powered Export Demand & Delivery Time Prediction System  
**Technology Stack:** Flask (Python), MongoDB, Scikit-learn (ML)  
**Purpose:** Help exporters predict product demand in target countries and estimate shipment delivery times using machine learning

---

## 📁 Directory Structure & File Analysis

### 🔧 Root Directory Files

#### **`app.py`** (590 lines)
**Purpose:** Main Flask application entry point  
**Key Components:**
- Flask app initialization and configuration
- MongoDB connection management with error handling
- MongoWrapper class for database access abstraction
- ML model initialization (demand_predictor, delivery_predictor)
- User authentication system using Flask-Login
- Main application routes

**Key Features:**
- Automatic MongoDB connection with retry logic
- Sample training data generation
- Model loading/training pipeline
- User session management

**Key Functions:**
- `initialize_models()` - Load or train ML models on startup
- `generate_sample_training_data()` - Create synthetic training data
- Routes: `/`, `/login`, `/register`, `/logout`, `/dashboard`, `/upload`, `/predict`, etc.

---

#### **`requirements.txt`** (17 dependencies)
**Purpose:** Python package dependencies  
**Key Dependencies:**
```
Flask==2.3.3                    # Web framework
Flask-Login==0.6.2             # User authentication
pymongo==4.5.0                 # MongoDB driver
pandas==2.2.3                  # Data manipulation
numpy==2.1.2                   # Numerical computing
scikit-learn==1.7.2            # Machine learning
matplotlib==3.9.2              # Plotting
seaborn==0.12.2                # Statistical visualization
plotly==5.16.1                 # Interactive charts
Werkzeug==2.3.7                # WSGI toolkit
python-dotenv==1.0.0           # Environment variables
joblib==1.3.1                  # Model serialization
```

---

#### **`pytest.ini`** (49 lines)
**Purpose:** Pytest configuration  
**Key Settings:**
- Test discovery patterns: `test_*.py`, `Test*` classes, `test_*` functions
- Test paths: `tests` directory
- Output formatting: verbose, short traceback, colored output
- Test markers: unit, integration, models, routes, config, utils, slow, requires_mongo
- Logging: File-based logging to `tests/pytest.log`
- Warning filters: Ignore deprecation warnings

---

#### **`setup.py`, `run.py`, `startup.py`**
**Purpose:** Application setup and launcher scripts  
- Application entry points and initialization
- Environment setup

---

#### **`.env` and `.env.example`**
**Purpose:** Environment variable configuration  
**Key Variables:**
- `SECRET_KEY` - Flask session encryption key
- `MONGO_URI` - MongoDB connection string
- `FLASK_ENV` - Development/Production mode
- `MAX_CONTENT_LENGTH` - File upload size limit
- `MODEL_RETRAIN_INTERVAL` - ML model retraining frequency
- Email, API keys, and logging configurations

---

#### **Miscellaneous Documentation Files**
- `README.md` - Project overview
- `STARTUP_GUIDE.md` - Setup instructions
- `QUICK_REFERENCE_GUIDE.md` - Developer quick reference
- `TESTS_SUMMARY.md` - Test documentation
- Various analysis and summary documents

---

## 🤖 ML Models Directory (`/models`)

### **`demand_predictor.py`** (283 lines)
**Purpose:** Predict product demand for specific countries  
**Algorithm:** RandomForestRegressor (100 trees, max_depth=10)

**Key Methods:**
- `__init__()` - Initialize model with hyperparameters
- `prepare_features()` - Feature engineering (date extraction, encoding, scaling)
- `train()` - Train model with evaluation metrics
- `predict()` - Predict demand for product-country combination
- `predict_trend()` - Forecast demand for next N months
- `save_model()` / `load_model()` - Model persistence with joblib

**Features Engineered:**
- Date features: year (relative), month, quarter, day_of_year, is_year_end
- Categorical encoding: product, country (LabelEncoder)
- Interaction features: product_country_interaction
- Target variable: quantity (demand)

**Model Metrics Returned:**
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- R² Score (Coefficient of determination)
- Feature importance rankings

---

### **`delivery_predictor.py`** (362 lines)
**Purpose:** Predict shipment delivery times  
**Algorithm:** RandomForestRegressor (150 trees, max_depth=12)

**Key Methods:**
- `__init__()` - Initialize with country distance mappings
- `prepare_features()` - Feature engineering specific to delivery
- `train()` - Train model with evaluation metrics
- `predict()` - Predict delivery time for shipment
- `predict_seasonal_trends()` - Delivery times across seasons
- `get_country_rankings()` - Rank countries by delivery speed
- `save_model()` / `load_model()` - Model persistence

**Features Engineered:**
- Date features: year, month, quarter, day_of_week, is_weekend, is_month_end, season
- Country distances: Pre-mapped baseline shipping days (20-38 days depending on destination)
- Quantity features: quantity_log (log transform), is_large_shipment flag
- Interaction features: product_country_interaction, quantity_distance_interaction
- Target variable: delivery_days

**Country Distance Mapping:**
- North America: USA (20), Canada (18), Mexico (25)
- Europe: UK (15), France (16), Germany (17), etc.
- Asia Pacific: China (30), Japan (25), Australia (35)
- Other regions: Africa, South America, Middle East

**Urgency Levels:**
- Express: ≤10 days
- Standard: 11-20 days
- Economy: 21-35 days
- Slow: >35 days

---

### **`__init__.py`**
**Purpose:** Package initialization (empty file)

---

### **Model Files (Serialized)**
- `demand_model.pkl` - Pre-trained demand prediction model
- `delivery_model.pkl` - Pre-trained delivery time prediction model

---

## ⚙️ Configuration Directory (`/config`)

### **`config.py`** (31 lines)
**Purpose:** Centralized application configuration

**Configuration Classes:**
- `Config` - Base configuration (shared across environments)
  - SECRET_KEY: Flask session key (from env or default)
  - MONGO_URI: MongoDB connection string
  - UPLOAD_FOLDER: CSV upload directory
  - MAX_CONTENT_LENGTH: 16MB file size limit
  - `debug_config()` - Debug logging method

- `DevelopmentConfig` - Development settings (DEBUG=True)
- `ProductionConfig` - Production settings (DEBUG=False)

**Config Dictionary:**
```python
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
```

---

## 🧪 Tests Directory (`/tests`)

### **`conftest.py`** (128 lines)
**Purpose:** Pytest fixtures and test configuration

**Key Fixtures:**
- `sample_training_data()` - 500 rows of ML training data
- `sample_prediction_data()` - Single row for predictions
- `flask_app()` - Configured Flask test application
- `client()` - Flask test client
- `mock_mongo()` - Mocked MongoDB database
- `mock_user_data()` - Sample user document
- `mock_export_data()` - Sample export document
- `mock_prediction_data()` - Sample prediction document

---

### **`test_app_routes.py`** (Multiple test classes)
**Purpose:** Test Flask application routes

**Test Classes:**
- `TestIndexRoute` - Tests for index route
- `TestConnectionStatusRoute` - Tests for connection status endpoint
- Additional route tests for authentication, dashboard, predictions

---

### **`test_demand_predictor.py`** (Comprehensive tests)
**Purpose:** Unit tests for DemandPredictor model

**Test Classes:**
- `TestDemandPredictorInit` - Model initialization tests
- `TestDemandPredictorFeaturePreparation` - Feature engineering tests
- Additional tests for training, prediction, trend forecasting

**Tests Cover:**
- RandomForest hyperparameter verification
- Feature extraction (dates, categorical encoding)
- Model training and evaluation
- Prediction accuracy
- Trend forecasting

---

### **`test_delivery_predictor.py`**
**Purpose:** Unit tests for DeliveryTimePredictor model  
**Similar structure to demand predictor tests**

---

### **`test_authentication_and_uploads.py`**
**Purpose:** Tests for user authentication and file uploads  
**Covers:** User registration, login, logout, CSV upload handling

---

### **`test_config.py`**
**Purpose:** Configuration loading and validation tests

---

### **`test_model_integration.py`**
**Purpose:** Tests for model integration with Flask app

---

### **`test_utilities.py`**
**Purpose:** Tests for utility functions

---

### **`__init__.py`**
**Purpose:** Make tests directory a Python package

---

### **`pytest.log`**
**Purpose:** Test execution log file

---

### **Documentation:**
- `README.md` - Test suite documentation
- `QUICK_START.md` - Quick test execution guide

---

## 📄 Templates Directory (`/templates`)

**Template Files (21 total):**

### Basic Templates (Original):
- `base.html` - Base template layout
- `index.html` - Home page
- `login.html` - Login page
- `register.html` - Registration page
- `dashboard.html` - User dashboard
- `upload.html` - Data upload page
- `predictions.html` - Predictions display page
- `admin.html` - Admin panel

### Enhanced Templates (Enhanced UI):
- `enhanced-base.html` - Enhanced base layout
- `enhanced-index.html` - Enhanced home page
- `enhanced-login.html` - Enhanced login
- `enhanced-register.html` - Enhanced registration
- `enhanced-dashboard.html` - Enhanced dashboard
- `enhanced-upload.html` - Enhanced upload page
- `enhanced-predictions.html` - Enhanced predictions

### Clean-Enhanced Templates (Latest/Production):
- `clean-enhanced-base.html` - Clean, modern base layout
- `clean-enhanced-index.html` - Clean home page
- `clean-enhanced-login.html` - Clean login page
- `clean-enhanced-register.html` - Clean registration
- `clean-enhanced-dashboard.html` - Clean dashboard

**Template Purpose:**
- User interface for Flask routes
- Form handling for authentication and uploads
- Display of prediction results and charts
- Dashboard with statistics and charts

---

## 🎨 Static Files Directory (`/static`)

### **CSS Files:**
- `style.css` - Basic styling
- `enhanced-style.css` - Enhanced styling with modern design

**CSS Coverage:**
- Navigation and layout
- Form styling
- Chart/graph styling
- Responsive design elements
- Color schemes and typography

---

### **JavaScript Files:**
- `app.js` - Main application JavaScript
  - Form validation
  - AJAX requests
  - Dynamic UI updates
  - Event handling

- `prediction-enhancements.js` - Enhanced prediction features
  - Chart.js integration
  - Interactive visualizations
  - Real-time prediction updates
  - Trend graph rendering

---

## 📊 Key Data Directories

### **`/uploads`**
**Purpose:** CSV file storage for user-uploaded data  
**Files:** User-uploaded CSV files with historical export data

---

### **`/data`**
**Purpose:** Sample and processed data storage  
**Files:** `sample_data.csv` - Example CSV for testing

---

### **`/logs`**
**Purpose:** Application and test logs  
**Files:** Application runtime logs and test execution logs

---

## 🔄 Project Flow & Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface (Templates)                │
│  - Login/Register Pages                                     │
│  - Dashboard with Statistics                                │
│  - Upload CSV Data Interface                                │
│  - Predictions Display with Charts                          │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│              Flask Web Application (app.py)                 │
│  - Route handlers for all endpoints                         │
│  - User authentication (Flask-Login)                        │
│  - Session management                                       │
│  - File upload processing                                   │
└────────────────────────────┬────────────────────────────────┘
                             │
        ┌────────────────────┴────────────────────┐
        │                                         │
┌───────▼──────────────────┐    ┌───────────────▼──────┐
│  MongoDB Database        │    │  ML Models            │
│  - users collection      │    │  - DemandPredictor   │
│  - exports collection    │    │  - DeliveryPredictor │
│  - predictions coll.     │    │  (sklearn RandomForest)
└──────────────────────────┘    └──────────────────────┘
```

---

## 🎯 Main Features

### 1. **User Authentication**
- Registration with email verification
- Secure password hashing
- Session management
- Role-based access (exporter, admin)

### 2. **Data Management**
- CSV upload functionality
- Data validation and normalization
- Historical data processing (2010-2025)
- MongoDB storage

### 3. **ML Predictions**
- **Demand Prediction**: Forecast product demand by country
- **Delivery Time Prediction**: Estimate shipment delivery times
- **Trend Analysis**: 6-month demand forecasting
- **Seasonal Analysis**: Delivery time variations by season

### 4. **Dashboard & Analytics**
- User-specific statistics
- Prediction history
- Charts and visualizations
- Export planning insights

---

## 📊 Data Model

### MongoDB Collections:

**users:**
```json
{
  "_id": ObjectId,
  "username": string,
  "email": string,
  "password": string (hashed),
  "company": string,
  "role": string,
  "created_at": datetime
}
```

**exports:**
```json
{
  "_id": ObjectId,
  "user_id": ObjectId,
  "filename": string,
  "upload_date": datetime,
  "rows_count": integer,
  "status": string
}
```

**predictions:**
```json
{
  "_id": ObjectId,
  "user_id": ObjectId,
  "product": string,
  "country": string,
  "predicted_demand": integer,
  "predicted_delivery_days": integer,
  "confidence": float,
  "created_at": datetime
}
```

---

## 🔐 Security Features

- **Password Hashing**: Werkzeug security functions
- **Session Management**: Flask-Login with secure session tokens
- **File Upload**: Secure filename handling with werkzeug
- **Database Connection**: MongoDB Atlas with SSL/TLS
- **Configuration**: Environment variable management with python-dotenv
- **CSRF Protection**: Optional in configuration

---

## 🧪 Testing Infrastructure

**Test Framework:** pytest  
**Test Coverage Areas:**
- Unit tests for ML models
- Integration tests for Flask routes
- Authentication flow tests
- File upload processing tests
- Configuration validation
- Model training and prediction accuracy

**Test Execution:**
```bash
pytest tests/                           # Run all tests
pytest -v                               # Verbose output
pytest tests/test_demand_predictor.py   # Specific test file
pytest -m unit                          # Run tests with marker
```

---

## 🚀 Deployment Considerations

### Environment Setup:
1. Install dependencies: `pip install -r requirements.txt`
2. Configure `.env` file with MongoDB URI and secret key
3. Create upload directory: `mkdir uploads`
4. Initialize models: `python app.py`
5. Run tests: `pytest tests/`
6. Start application: `python run.py`

### Production Deployment:
- Use production config: `DevelopmentConfig` → `ProductionConfig`
- Enable SSL/TLS for MongoDB
- Use environment-specific secret keys
- Set up gunicorn/nginx for WSGI
- Configure logging and monitoring

---

## 📈 Model Performance

Both ML models use RandomForestRegressor with metrics:
- **Mean Absolute Error (MAE)** - Average prediction error
- **Root Mean Squared Error (RMSE)** - Penalizes larger errors
- **R² Score** - Model fit quality (0-1 scale)

Feature importance ranking identifies key predictive factors.

---

## 🔄 Development Workflow

1. **Code Changes:** Modify Python files in `/app`, `/models`
2. **Testing:** Run pytest suite to validate changes
3. **Database:** Update MongoDB collections as needed
4. **Frontend:** Update templates in `/templates` and styles in `/static`
5. **Deployment:** Push to production with verified tests

---

## 📝 Summary

This is a comprehensive Flask-based ML application for export demand and delivery prediction. The system integrates:

- **Backend:** Flask with MongoDB
- **ML:** Scikit-learn RandomForest models
- **Frontend:** Jinja2 templates with modern UI
- **Testing:** Comprehensive pytest suite
- **Deployment:** Environment-based configuration

The project follows best practices for:
- Separation of concerns (models, config, routes)
- Database abstraction (MongoWrapper)
- Model persistence (joblib)
- Security (password hashing, session management)
- Testing (fixtures, mocking, markers)
