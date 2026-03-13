# Complete Routes & API Reference Guide

## 🌐 HTTP Routes Overview

### Route Summary Table

| Method | Route | Auth Required | Purpose | Response |
|--------|-------|---------------|---------|----------|
| GET | / | No | Home page | HTML template |
| GET | /login | No | Login form | HTML template |
| POST | /login | No | Process login | Redirect or form |
| GET | /register | No | Registration form | HTML template |
| POST | /register | No | Process registration | Redirect or form |
| GET | /logout | Yes | Logout user | Redirect to index |
| GET | /dashboard | Yes | User dashboard | HTML with stats |
| GET | /upload | Yes | Upload form | HTML template |
| POST | /upload | Yes | Process CSV upload | JSON results |
| GET | /predict | Yes | Prediction interface | HTML template |
| POST | /predict | Yes | Generate prediction | JSON result |
| GET | /connection-status | No | Database status | JSON status |
| GET | /api/predict | Yes | API prediction | JSON result |

---

## 📍 Route Details

### 1. HOME PAGE
```
GET /
├── Authentication: NOT REQUIRED
├── Template: clean-enhanced-index.html
├── Purpose: Display home page with introduction
├── Parameters: None
├── Response:
│   ├── Status: 200 OK
│   └── Body: Rendered HTML template
└── Usage: Initial landing page, navigation hub
```

**Code in app.py:**
```python
@app.route('/')
def index():
    return render_template('clean-enhanced-index.html')
```

---

### 2. CONNECTION STATUS CHECK
```
GET /connection-status
├── Authentication: NOT REQUIRED (public API)
├── Content-Type: application/json
├── Purpose: Check MongoDB connection status
├── Parameters: None
├── Response (Success):
│   {
│     "status": "connected",
│     "message": "MongoDB Atlas connection successful",
│     "database": "export_prediction_db"
│   }
├── Response (Disconnected):
│   {
│     "status": "disconnected",
│     "message": "MongoDB connection not available"
│   }
│   Status Code: 500
└── Response (Error):
   {
     "status": "error",
     "message": "Connection test failed: [error details]"
   }
   Status Code: 500
```

**Code in app.py:**
```python
@app.route('/connection-status')
def connection_status():
    if not mongo or mongo.db is None:
        return jsonify({
            'status': 'disconnected',
            'message': 'MongoDB connection not available'
        }), 500
    
    try:
        mongo.client.admin.command('ping')
        return jsonify({
            'status': 'connected',
            'message': 'MongoDB Atlas connection successful',
            'database': 'export_prediction_db'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Connection test failed: {str(e)}'
        }), 500
```

**Usage:** Health check for deployment monitoring

---

### 3. LOGIN FORM (Display)
```
GET /login
├── Authentication: NOT REQUIRED
├── Template: clean-enhanced-login.html (or login.html as fallback)
├── Purpose: Display login form
├── Parameters: None
├── Flash Messages:
│   └── "Database connection unavailable..." (if mongo down)
└── Response: Rendered HTML form
```

**Code in app.py:**
```python
@app.route('/login', methods=['GET', 'POST'])
def login():
    if not mongo or mongo.db is None:
        flash('Database connection unavailable...', 'error')
        return render_template('clean-enhanced-login.html')
    
    if request.method == 'POST':
        # POST handling below
    
    return render_template('login.html')
```

---

### 4. LOGIN PROCESSING
```
POST /login
├── Authentication: NOT REQUIRED
├── Content-Type: application/x-www-form-urlencoded
├── Purpose: Authenticate user and create session
├── Request Parameters:
│   ├── username: string (required)
│   └── password: string (required)
├── Database Query:
│   └── db.users.find_one({'username': username})
├── Response (Success):
│   ├── Status: 302 Redirect
│   ├── Location: /dashboard
│   ├── Flash Message: "Logged in successfully!"
│   └── Session: Set user session cookie
├── Response (Invalid Credentials):
│   ├── Status: 200 OK
│   ├── Template: login.html
│   └── Flash Message: "Invalid username or password!"
└── Response (DB Error):
   ├── Status: 200 OK
   ├── Template: login.html
   └── Flash Message: "Login failed due to database error..."
```

**Code in app.py:**
```python
if request.method == 'POST':
    username = request.form['username']
    password = request.form['password']
    
    try:
        user_data = mongo.db.users.find_one({'username': username})
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    except Exception as e:
        flash('Login failed due to database error...', 'error')
        print(f"Login error: {str(e)}")
```

**User Object Created:**
```python
class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.role = user_data.get('role', 'exporter')
        self.company = user_data.get('company', '')
```

---

### 5. REGISTRATION FORM (Display)
```
GET /register
├── Authentication: NOT REQUIRED
├── Template: clean-enhanced-register.html (or register.html)
├── Purpose: Display registration form
├── Parameters: None
├── Flash Messages:
│   └── "Database connection unavailable..." (if mongo down)
└── Response: Rendered HTML form
```

---

### 6. REGISTRATION PROCESSING
```
POST /register
├── Authentication: NOT REQUIRED
├── Content-Type: application/x-www-form-urlencoded
├── Purpose: Create new user account
├── Request Parameters:
│   ├── username: string (required)
│   ├── email: string (required, email format)
│   ├── password: string (required, min 6 chars)
│   └── company: string (optional)
├── Validation Steps:
│   ├── Check if username exists: db.users.find_one({'username': username})
│   ├── Check if email exists: db.users.find_one({'email': email})
│   └── Hash password: generate_password_hash(password)
├── Database Insert:
│   └── db.users.insert_one({
│         username, email, password (hashed), company,
│         role: 'exporter', created_at: datetime.utcnow()
│       })
├── Response (Success):
│   ├── Status: 302 Redirect
│   ├── Location: /login
│   └── Flash: "Registration successful! Please log in."
├── Response (Duplicate Username):
│   ├── Status: 200 OK
│   ├── Template: clean-enhanced-register.html
│   └── Flash: "Username already exists!"
├── Response (Duplicate Email):
│   ├── Status: 200 OK
│   ├── Template: clean-enhanced-register.html
│   └── Flash: "Email already registered!"
└── Response (DB Error):
   ├── Status: 200 OK
   └── Flash: "Registration failed due to database error..."
```

**Code in app.py:**
```python
if request.method == 'POST':
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    company = request.form.get('company', '')
    
    try:
        if mongo.db.users.find_one({'username': username}):
            flash('Username already exists!', 'error')
            return render_template('clean-enhanced-register.html')
        
        if mongo.db.users.find_one({'email': email}):
            flash('Email already registered!', 'error')
            return render_template('clean-enhanced-register.html')
        
        hashed_password = generate_password_hash(password)
        user_data = {
            'username': username,
            'email': email,
            'password': hashed_password,
            'company': company,
            'role': 'exporter',
            'created_at': datetime.utcnow()
        }
        
        mongo.db.users.insert_one(user_data)
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
        
    except Exception as e:
        flash('Registration failed...', 'error')
        print(f"Registration error: {str(e)}")
```

---

### 7. LOGOUT
```
GET /logout
├── Authentication: REQUIRED (@login_required)
├── Purpose: End user session and logout
├── Parameters: None
├── Session Handling: logout_user() clears session
├── Response:
│   ├── Status: 302 Redirect
│   ├── Location: /
│   └── Flash: "Logged out successfully!"
└── Usage: Accessible only to authenticated users
```

**Code in app.py:**
```python
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))
```

---

### 8. DASHBOARD
```
GET /dashboard
├── Authentication: REQUIRED (@login_required)
├── Template: clean-enhanced-dashboard.html
├── Purpose: Display user dashboard with statistics
├── Database Queries:
│   ├── Get recent uploads:
│   │   db.exports.find({'user_id': ObjectId(current_user.id)})
│   │   .sort('upload_date', -1).limit(5)
│   │
│   └── Get prediction statistics:
│       db.predictions.aggregate([
│         {'$match': {'user_id': ObjectId(current_user.id)}},
│         {'$group': {
│           '_id': None,
│           'total_predictions': {'$sum': 1},
│           'avg_demand': {'$avg': '$predicted_demand'},
│           'avg_delivery_time': {'$avg': '$predicted_delivery_days'}
│         }}
│       ])
├── Template Context:
│   {
│     'recent_uploads': [list of export documents],
│     'stats': {
│       'total_predictions': integer,
│       'avg_demand': float,
│       'avg_delivery_time': float
│     }
│   }
└── Response:
   ├── Status: 200 OK
   └── Body: Rendered dashboard HTML
```

**Code in app.py:**
```python
@app.route('/dashboard')
@login_required
def dashboard():
    if not mongo or mongo.db is None:
        flash('Database connection unavailable.', 'error')
        return render_template('clean-enhanced-dashboard.html', 
                             recent_uploads=[], stats={})
    
    recent_uploads = list(mongo.db.exports.find(
        {'user_id': ObjectId(current_user.id)}
    ).sort('upload_date', -1).limit(5))
    
    prediction_stats = mongo.db.predictions.aggregate([
        {'$match': {'user_id': ObjectId(current_user.id)}},
        {'$group': {
            '_id': None,
            'total_predictions': {'$sum': 1},
            'avg_demand': {'$avg': '$predicted_demand'},
            'avg_delivery_time': {'$avg': '$predicted_delivery_days'}
        }}
    ])
    stats = list(prediction_stats)
    
    return render_template('clean-enhanced-dashboard.html', 
                         recent_uploads=recent_uploads, 
                         stats=stats[0] if stats else {})
```

---

### 9. UPLOAD PAGE (Display)
```
GET /upload
├── Authentication: REQUIRED (@login_required)
├── Template: enhanced-upload.html
├── Purpose: Display CSV upload form
├── Parameters: None
└── Response: Rendered upload form HTML
```

---

### 10. UPLOAD & PROCESS CSV
```
POST /upload
├── Authentication: REQUIRED (@login_required)
├── Content-Type: multipart/form-data
├── Purpose: Upload and process CSV file
├── Request:
│   ├── file: CSV file (required)
│   └── Max size: 16MB (MAX_CONTENT_LENGTH)
│
├── Processing Steps:
│   1. Validate file present and .csv extension
│   2. Generate secure filename
│   3. Save to uploads/ directory
│   4. Read CSV with pandas
│   5. Validate required columns: [product, country, quantity, date]
│   6. For each row:
│   │   ├── demand_model.predict(product, country)
│   │   ├── delivery_model.predict(product, country, quantity)
│   │   └── Store in db.predictions collection
│   7. Create export record in db.exports
│   8. Return results
│
├── Response (Success):
│   {
│     "status": "success",
│     "message": "CSV processed successfully",
│     "rows_processed": integer,
│     "predictions": [
│       {
│         "product": string,
│         "country": string,
│         "predicted_demand": integer,
│         "predicted_delivery_days": integer,
│         "confidence": float
│       },
│       ...
│     ]
│   }
│
├── Response (No File):
│   ├── Status: 302 Redirect (back to upload page)
│   └── Flash: "No file selected!"
│
├── Response (Invalid Format):
│   ├── Status: 302 Redirect
│   └── Flash: "Invalid CSV format..."
│
└── Response (DB Error):
   ├── Status: 200 OK / 302 Redirect
   └── Flash: "Error storing predictions..."
```

**Code Snippet:**
```python
@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_data():
    if request.method == 'POST':
        # File validation
        if 'file' not in request.files:
            flash('No file selected!', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '' or not file.filename.endswith('.csv'):
            flash('No file selected!', 'error')
            return redirect(request.url)
        
        # Save and process
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process CSV
        df = pd.read_csv(filepath)
        required_columns = ['product', 'country', 'quantity', 'date']
        if not all(col in df.columns for col in required_columns):
            flash('Invalid CSV format...', 'error')
            return redirect(request.url)
        
        # Generate predictions for each row
        predictions = []
        for idx, row in df.iterrows():
            demand_pred = demand_model.predict(row['product'], row['country'])
            delivery_pred = delivery_model.predict(
                row['product'], row['country'], row['quantity']
            )
            predictions.append({...})
            
            # Store in DB
            mongo.db.predictions.insert_one({...})
```

---

### 11. PREDICTION PAGE (Display)
```
GET /predict
├── Authentication: REQUIRED (@login_required)
├── Template: enhanced-predictions.html
├── Purpose: Display prediction interface
├── Parameters: None
└── Response: Rendered prediction form HTML
```

---

### 12. GENERATE PREDICTION
```
POST /predict
├── Authentication: REQUIRED (@login_required)
├── Content-Type: application/json or application/x-www-form-urlencoded
├── Purpose: Generate single prediction
├── Request Parameters:
│   ├── product: string (required)
│   ├── country: string (required)
│   ├── quantity: integer (optional, default 500)
│   └── reference_date: ISO format date (optional, default today)
│
├── Processing:
│   ├── demand_prediction = demand_model.predict(product, country)
│   ├── delivery_prediction = delivery_model.predict(
│   │     product, country, quantity, reference_date)
│   └── Store in db.predictions
│
├── Response (Success):
│   {
│     "status": "success",
│     "demand_prediction": {
│       "predicted_demand": integer,
│       "confidence": float,
│       "product": string,
│       "country": string
│     },
│     "delivery_prediction": {
│       "predicted_delivery_days": integer,
│       "confidence": float,
│       "urgency_level": string, // "Express", "Standard", etc
│       "estimated_arrival": "YYYY-MM-DD"
│     }
│   }
│
└── Response (Error):
   {
     "status": "error",
     "message": "Prediction failed..."
   }
   Status Code: 400
```

**Usage Pattern:**
```javascript
// AJAX call from frontend
fetch('/predict', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    product: 'Electronics',
    country: 'USA',
    quantity: 1500
  })
})
.then(res => res.json())
.then(data => {
  // Update UI with predictions
  if (data.status === 'success') {
    displayDemandChart(data.demand_prediction);
    displayDeliveryInfo(data.delivery_prediction);
  }
})
```

---

### 13. API PREDICT ENDPOINT
```
GET /api/predict
├── Authentication: REQUIRED (@login_required)
├── Content-Type: application/json
├── Purpose: RESTful API for predictions
├── Query Parameters:
│   ├── product: string (required)
│   ├── country: string (required)
│   ├── quantity: integer (optional)
│   └── output_format: "json" or "csv" (optional)
│
├── Response Format (JSON):
│   {
│     "success": boolean,
│     "data": {
│       "product": string,
│       "country": string,
│       "predicted_demand": integer,
│       "predicted_delivery_days": integer,
│       "timestamp": "ISO 8601 datetime"
│     },
│     "message": string
│   }
│
└── Example Calls:
   GET /api/predict?product=Electronics&country=USA&quantity=1500
   GET /api/predict?product=Textiles&country=UK
```

---

## 🔐 Route Access Control

### Public Routes (No Authentication Required)
```
GET  /
GET  /login
POST /login
GET  /register
POST /register
GET  /connection-status
```

### Protected Routes (Require Login)
```
GET  /logout
GET  /dashboard
GET  /upload
POST /upload
GET  /predict
POST /predict
GET  /api/predict
```

### Decorator Pattern
```python
@app.route('/protected-route')
@login_required  # Checks Flask-Login session
def protected_function():
    # current_user available here
    user_id = current_user.id
    username = current_user.username
```

---

## 📊 Common Request/Response Examples

### Example 1: Upload CSV
```bash
curl -X POST http://localhost:5000/upload \
  -H "Cookie: session=abc123..." \
  -F "file=@data.csv"
```

**Response:**
```json
{
  "status": "success",
  "message": "CSV processed successfully",
  "rows_processed": 50,
  "predictions": [
    {
      "product": "Electronics",
      "country": "USA",
      "predicted_demand": 2500,
      "predicted_delivery_days": 18,
      "confidence": 0.85
    }
  ]
}
```

---

### Example 2: Get Prediction
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -H "Cookie: session=abc123..." \
  -d '{
    "product": "Electronics",
    "country": "USA",
    "quantity": 1500
  }'
```

**Response:**
```json
{
  "status": "success",
  "demand_prediction": {
    "predicted_demand": 2456,
    "confidence": 0.87,
    "product": "Electronics",
    "country": "USA",
    "prediction_date": "2024-01-15"
  },
  "delivery_prediction": {
    "predicted_delivery_days": 18,
    "confidence": 0.92,
    "urgency_level": "Standard",
    "product": "Electronics",
    "country": "USA",
    "quantity": 1500,
    "ship_date": "2024-01-15",
    "estimated_arrival": "2024-02-02"
  }
}
```

---

### Example 3: Check Connection
```bash
curl http://localhost:5000/connection-status
```

**Response:**
```json
{
  "status": "connected",
  "message": "MongoDB Atlas connection successful",
  "database": "export_prediction_db"
}
```

---

## 🚨 Error Handling

### Common Error Scenarios

| Scenario | Status Code | Response |
|----------|------------|----------|
| Not Logged In | 302 | Redirect to /login |
| Invalid Credentials | 200 | Render form with error flash |
| Database Down | 500 | JSON error or error flash |
| Invalid CSV | 400/302 | Error message |
| File Too Large | 413 | Request Entity Too Large |
| Unknown Product/Country | 200 | Use default/fallback values |
| Model Not Trained | 500 | Error message |

---

## 📈 Route Performance Expectations

| Route | Avg Response Time | Max Time | Notes |
|-------|-------------------|----------|-------|
| GET / | <100ms | 200ms | Static template |
| POST /login | 50-200ms | 500ms | DB query + hash verify |
| POST /register | 100-300ms | 1s | DB insert + validation |
| GET /dashboard | 200-500ms | 2s | Multiple DB queries |
| POST /upload | 1-5s | 10s | File processing + predictions |
| POST /predict | 100-500ms | 2s | Model inference |
| GET /api/predict | 100-500ms | 2s | Model inference + JSON |
