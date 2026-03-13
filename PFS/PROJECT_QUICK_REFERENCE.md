# Project Quick Reference Guide

## 🎯 At a Glance

**Project Name:** PFS Export Prediction System  
**Type:** Flask Web Application with ML  
**Database:** MongoDB  
**ML Framework:** Scikit-learn (Random Forest)  
**Status:** Fully functional with test suite  

---

## 📂 What Each Directory Contains

| Directory | Purpose | Files | Size |
|-----------|---------|-------|------|
| `/` | Root application | app.py (590 lines), config, models | Main logic |
| `/models` | ML models | demand_predictor.py, delivery_predictor.py | ~600 lines |
| `/config` | Configuration | config.py | Settings |
| `/templates` | HTML files | 21 template files | UI |
| `/static` | CSS/JS | style.css, app.js, etc. | Frontend |
| `/tests` | Test suite | ~10 test files | ~2000 lines |
| `/uploads` | User uploads | CSV files | Data |

---

## 🔑 Key Files to Know

### Must Know (Critical)
```
app.py              → Main application (start here)
models/*.py         → ML models (understand predictions)
config/config.py    → Configuration (environment vars)
tests/conftest.py   → Test fixtures (for testing)
```

### Important (Understand)
```
templates/*.html    → UI templates
static/js/*.js      → Frontend logic
tests/test_*.py     → Unit tests
requirements.txt    → Dependencies
```

### Reference (When Needed)
```
.env                → Environment variables
pytest.ini          → Test configuration
README.md           → Project documentation
```

---

## 🚀 Getting Started

### 1. Setup (First Time)
```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file from example
copy .env.example .env
# Edit .env with your MongoDB URI and SECRET_KEY

# Create uploads directory
mkdir uploads

# Run tests to verify setup
pytest tests/
```

### 2. Run Application
```bash
python app.py
# Or
python run.py

# Access at http://localhost:5000
```

### 3. Run Tests
```bash
pytest tests/           # All tests
pytest -v             # Verbose
pytest -k "demand"    # Specific model
pytest -m unit        # Specific marker
```

---

## 📊 Core Concepts

### Two Main ML Models

**1. Demand Predictor**
- **Input:** Product, Country, Date
- **Output:** Predicted demand (quantity)
- **Algorithm:** RandomForest (100 trees)
- **Use Case:** "How much of this product will be demanded in this country?"

**2. Delivery Predictor**
- **Input:** Product, Country, Quantity, Ship Date
- **Output:** Predicted delivery days + urgency level
- **Algorithm:** RandomForest (150 trees)
- **Use Case:** "How long will it take to deliver to this country?"

### Authentication Flow
```
User → Register/Login → MongoDB users collection → Flask-Login session → Protected routes
```

### Prediction Flow
```
CSV Upload → Parse rows → For each row:
  ├→ DemandPredictor.predict() → predicted_demand
  ├→ DeliveryPredictor.predict() → predicted_delivery_days
  └→ Store in MongoDB predictions collection → Display on Dashboard
```

---

## 🔧 Common Tasks

### Add a New Route
```python
@app.route('/new-route')
@login_required  # If requires authentication
def new_route():
    # Your code here
    return render_template('template.html', data=data)
```

### Query MongoDB
```python
# Find one user
user = mongo.db.users.find_one({'username': 'john'})

# Find multiple
exports = list(mongo.db.exports.find({'user_id': ObjectId(user_id)}))

# Insert
mongo.db.predictions.insert_one({'product': 'Electronics', ...})

# Update
mongo.db.users.update_one({'_id': user_id}, {'$set': {'role': 'admin'}})
```

### Make a Prediction
```python
from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor

demand_model = DemandPredictor()
demand_model.load_model('models/demand_model.pkl')
prediction = demand_model.predict('Electronics', 'USA')
# Returns: {'predicted_demand': 2500, 'confidence': 0.85, ...}
```

### Run ML Models Manually
```python
# Train new model
import pandas as pd
from models.demand_predictor import DemandPredictor

data = pd.read_csv('data.csv')
model = DemandPredictor()
metrics = model.train(data)
model.save_model('models/demand_model.pkl')

# Use for prediction
result = model.predict('Electronics', 'USA')
print(result)
```

---

## 📋 Feature Overview

### User Features
- ✅ User registration with email
- ✅ Secure login/logout
- ✅ Personal dashboard with statistics
- ✅ CSV file upload
- ✅ View predictions history
- ✅ Generate predictions for products

### Admin Features
- ✅ User management (future)
- ✅ Model retraining (future)
- ✅ System statistics (future)

### ML Features
- ✅ Demand prediction by product and country
- ✅ Delivery time estimation
- ✅ Trend forecasting (6 months)
- ✅ Seasonal analysis
- ✅ Country rankings by delivery speed

---

## 🧪 Testing Quick Start

### Test Structure
```
conftest.py         → Fixtures (sample data, mock objects)
test_*.py          → Test classes and test functions
markers            → @pytest.mark.unit, @pytest.mark.integration, etc.
```

### Running Specific Tests
```bash
# All tests
pytest

# Routes tests only
pytest tests/test_app_routes.py

# Demand predictor tests
pytest tests/test_demand_predictor.py

# Unit tests only
pytest -m unit

# Integration tests
pytest -m integration

# Tests requiring MongoDB
pytest -m requires_mongo

# Show all test names
pytest --collect-only
```

### Fixtures Available
```python
def test_something(sample_training_data):      # 500 rows of ML data
    pass

def test_mongo(mock_mongo):                     # Mocked database
    pass

def test_app(flask_app):                        # Test Flask app
    pass

def test_user(mock_user_data):                  # Sample user
    pass
```

---

## 🗄️ Database Schema Quick Reference

### users Collection
```javascript
{
  _id: ObjectId,
  username: String (unique),
  email: String (unique),
  password: String (bcrypt),
  company: String,
  role: String, // "exporter" or "admin"
  created_at: ISODate
}
```

### exports Collection
```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  filename: String,
  upload_date: ISODate,
  rows_count: Number,
  status: String // "processing", "processed", "failed"
}
```

### predictions Collection
```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  product: String,
  country: String,
  predicted_demand: Number,
  predicted_delivery_days: Number,
  confidence: Number,
  created_at: ISODate
}
```

---

## 🔐 Security Checklist

- [ ] .env file is in .gitignore (never commit)
- [ ] MONGO_URI is set in .env (not hardcoded)
- [ ] SECRET_KEY is unique (not in repo)
- [ ] Passwords hashed with werkzeug
- [ ] HTTPS enabled in production
- [ ] Database backups configured
- [ ] Logs monitored for errors
- [ ] CORS properly configured
- [ ] Input validation on all routes
- [ ] SQL injection protection (using pymongo)

---

## 📈 Performance Tips

### Database Optimization
```
✓ Use indexes on user_id, created_at
✓ Batch operations when possible
✓ Use aggregation for complex queries
✓ Cache frequently accessed data
```

### Model Optimization
```
✓ Load models once at startup
✓ Use joblib for persistence
✓ Vectorize predictions for batches
✓ Cache model predictions
```

### Application Optimization
```
✓ Use blueprints for routes (future)
✓ Add caching with Redis (future)
✓ Implement pagination for lists
✓ Use CDN for static files (production)
```

---

## 🐛 Common Issues & Solutions

### Issue: MongoDB Connection Failed
```
Solution:
1. Check .env MONGO_URI is correct
2. Verify network connectivity to MongoDB Atlas
3. Check IP whitelist in MongoDB Atlas
4. Verify username/password in connection string
```

### Issue: Models Not Training
```
Solution:
1. Ensure sample data has 2000+ rows
2. Check for NaN values in data
3. Verify required columns exist
4. Check disk space for model .pkl files
```

### Issue: Tests Failing
```
Solution:
1. Run: pytest -v (see details)
2. Check conftest.py fixtures
3. Verify mock objects are correct
4. Check database connectivity
```

### Issue: CSV Upload Failing
```
Solution:
1. Check CSV has required columns: product, country, quantity, date
2. Verify CSV file size < 16MB
3. Check file format (UTF-8 encoding)
4. Ensure upload folder exists and is writable
```

---

## 📚 Learning Path

### For Frontend Developers
```
1. Start: templates/clean-enhanced-base.html
2. Then: static/css/enhanced-style.css
3. Then: static/js/app.js
4. Test: tests/test_app_routes.py
```

### For Backend Developers
```
1. Start: app.py (main routes)
2. Then: models/ (ML models)
3. Then: config/config.py (settings)
4. Test: tests/test_*.py (all tests)
```

### For ML Engineers
```
1. Start: models/demand_predictor.py
2. Then: models/delivery_predictor.py
3. Then: app.py (initialize_models)
4. Test: tests/test_*_predictor.py
```

### For DevOps
```
1. Start: requirements.txt (dependencies)
2. Then: .env.example (configuration)
3. Then: pytest.ini (testing)
4. Then: deployment strategy
```

---

## 🔗 Quick Links

### Important Directories
- Main App: `d:\projects\PFS expo1\app.py`
- Models: `d:\projects\PFS expo1\models\`
- Templates: `d:\projects\PFS expo1\templates\`
- Tests: `d:\projects\PFS expo1\tests\`
- Config: `d:\projects\PFS expo1\config\`

### Key URLs (When Running)
- Home: http://localhost:5000/
- Login: http://localhost:5000/login
- Register: http://localhost:5000/register
- Dashboard: http://localhost:5000/dashboard (requires login)
- Status: http://localhost:5000/connection-status

### Important Files
- Dependencies: `requirements.txt`
- Environment: `.env`
- Tests Config: `pytest.ini`
- Database: MongoDB Atlas

---

## 💡 Quick Tips

### Use This to...

**Check if MongoDB is connected:**
```bash
curl http://localhost:5000/connection-status
```

**Run all tests:**
```bash
pytest tests/ -v
```

**Start the app:**
```bash
python app.py
```

**Create new user:**
```
1. Navigate to http://localhost:5000/register
2. Fill in details
3. Click register
4. Login with credentials
```

**Upload and predict:**
```
1. Login to dashboard
2. Click "Upload Data"
3. Select CSV file
4. View predictions
```

**Train models manually:**
```python
python models/demand_predictor.py
python models/delivery_predictor.py
```

---

## 📞 Getting Help

### Documentation
- `PROJECT_COMPREHENSIVE_ANALYSIS.md` - Full overview
- `DETAILED_COMPONENT_ANALYSIS.md` - Component details
- `ROUTES_AND_API_REFERENCE.md` - All routes explained
- `FILE_STRUCTURE_REFERENCE.md` - File organization

### Code Examples
- Look in `tests/` for usage examples
- Check `app.py` for route implementations
- Review `models/` for ML usage

### Common Commands
```bash
# Run application
python app.py

# Run tests
pytest tests/

# Check specific test
pytest tests/test_demand_predictor.py -v

# Run with coverage
pytest tests/ --cov

# Check connection
curl http://localhost:5000/connection-status
```

---

## ✅ Pre-Deployment Checklist

- [ ] All tests passing: `pytest tests/`
- [ ] .env configured with production values
- [ ] MongoDB connection verified
- [ ] Models trained and saved
- [ ] Static files collected (if using CDN)
- [ ] Logging configured
- [ ] Error handling tested
- [ ] Database backups set up
- [ ] HTTPS enabled
- [ ] Environment variables set
- [ ] Performance tested
- [ ] Security audit completed

---

## 🎓 Quick Examples

### Make a prediction programmatically
```python
from models.demand_predictor import DemandPredictor
predictor = DemandPredictor()
predictor.load_model('models/demand_model.pkl')
result = predictor.predict('Electronics', 'USA')
print(f"Predicted demand: {result['predicted_demand']}")
```

### Query user data
```python
from app import mongo
from bson import ObjectId

user = mongo.db.users.find_one({'username': 'john'})
predictions = list(mongo.db.predictions.find(
    {'user_id': ObjectId(user['_id'])}
))
```

### Write to database
```python
from app import mongo
from datetime import datetime

mongo.db.predictions.insert_one({
    'user_id': ObjectId(user_id),
    'product': 'Electronics',
    'country': 'USA',
    'predicted_demand': 2500,
    'predicted_delivery_days': 18,
    'confidence': 0.85,
    'created_at': datetime.utcnow()
})
```

---

## 📊 Project Statistics

| Metric | Value |
|--------|-------|
| Python Files | 15+ |
| Total Lines of Code | ~3000+ |
| Test Files | 8 |
| Test Lines | ~2000+ |
| HTML Templates | 21 |
| CSS Files | 2 |
| JS Files | 2 |
| Database Collections | 3 |
| API Endpoints | 13+ |
| ML Models | 2 |

---

## 🎯 Next Steps

1. **Run the application:** `python app.py`
2. **Access the UI:** http://localhost:5000
3. **Create an account:** Register on the platform
4. **Upload test data:** Use `sample_data.csv`
5. **Review predictions:** Check the dashboard
6. **Run tests:** `pytest tests/` to verify
7. **Read documentation:** Check analysis files
8. **Explore code:** Start with `app.py`

---

**Last Updated:** Project Analysis Complete  
**Status:** ✅ Production Ready (with tests)  
**Maintainers:** Development Team
