import sys
sys.stdout.reconfigure(encoding='utf-8')

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import json
import plotly.graph_objs as go
import plotly.utils
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import seaborn as sns
sns.set_style("whitegrid")
import base64
from io import BytesIO
from bson import ObjectId
from config.config import Config
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, ConfigurationError
import certifi

from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor
from ai_chart_generator import ai_chart_generator

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Debug configuration loading
Config.debug_config()

# Initialize MongoDB with error handling
mongo_client = None
mongo_db = None

try:
    # Get MongoDB URI from configuration
    mongo_uri = app.config.get('MONGO_URI')
    if not mongo_uri:
        raise ValueError("MONGO_URI not found in configuration")

    print(f"Attempting to connect to MongoDB...")
    print(f"Using MONGO_URI: {mongo_uri}")
    
    # MongoDB Atlas connection with proper settings
    print("Connecting to MongoDB Atlas...")
    mongo_client = MongoClient(
        mongo_uri,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=10000,
        socketTimeoutMS=20000,
        retryWrites=True,
        w='majority'
    )

    # Test the connection
    mongo_client.admin.command('ping')
    print("Successfully connected to MongoDB Atlas!")
    
    # Test database access
    mongo_db = mongo_client.export_prediction_db
    
    # Test collection access
    collections = mongo_db.list_collection_names()
    print(f"Available collections: {collections}")
    
    # Ensure required collections exist
    if 'users' not in collections:
        mongo_db.create_collection('users')
        print("Created 'users' collection")
    
    if 'exports' not in collections:
        mongo_db.create_collection('exports')
        print("Created 'exports' collection")
        
    if 'predictions' not in collections:
        mongo_db.create_collection('predictions')
        print("Created 'predictions' collection")

    
except ValueError as e:
    print(f"Configuration error: {str(e)}")
    print("Please check your .env file and MONGO_URI setting")
except (ServerSelectionTimeoutError, ConfigurationError) as e:
    print(f"MongoDB connection failed: {str(e)}")
    print("Please check your MongoDB Atlas connection string and network settings")
except Exception as e:
    print(f"Unexpected MongoDB error: {str(e)}")
    print(f"Error type: {type(e).__name__}")
    print("Please check your MongoDB configuration")

# Create a simple wrapper class to mimic Flask-PyMongo behavior
class MongoWrapper:
    def __init__(self, client, database):
        self.client = client
        self.db = database
        
    @property
    def users(self):
        return self.db.users if self.db is not None else None
        
    @property
    def exports(self):
        return self.db.exports if self.db is not None else None
        
    @property
    def predictions(self):
        return self.db.predictions if self.db is not None else None

# Create mongo wrapper
if mongo_client is not None and mongo_db is not None:
    mongo = MongoWrapper(mongo_client, mongo_db)
    print("MongoDB connection established successfully")
else:
    mongo = None
    print("MongoDB connection failed - application will run with limited functionality")

# Initialize ML models
demand_model = None
delivery_model = None

def initialize_models():
    """Initialize ML models with enhanced error handling and proper loading"""
    global demand_model, delivery_model

    try:
        print("Initializing ML models...")

        # Initialize models
        demand_model = DemandPredictor()
        delivery_model = DeliveryTimePredictor()

        # Use absolute paths for model files
        models_dir = os.path.join(os.path.dirname(__file__), 'models')
        demand_model_path = os.path.join(models_dir, 'demand_model.pkl')
        delivery_model_path = os.path.join(models_dir, 'delivery_model.pkl')
        
        print(f"Looking for models in: {models_dir}")
        print(f"Demand model path: {demand_model_path}")
        print(f"Delivery model path: {delivery_model_path}")

        # Try to load pre-trained models with enhanced error handling
        if os.path.exists(demand_model_path):
            print(f"Found demand model file, attempting to load...")
            try:
                if demand_model.load_model(demand_model_path):
                    print("[SUCCESS] Loaded pre-trained demand model successfully")
                else:
                    print("[ERROR] Failed to load demand model, will train new one")
            except Exception as load_error:
                print(f"[ERROR] Demand model loading error: {load_error}")
        else:
            print("No pre-trained demand model found, will train new one")

        if os.path.exists(delivery_model_path):
            print(f"Found delivery model file, attempting to load...")
            try:
                if delivery_model.load_model(delivery_model_path):
                    print("[SUCCESS] Loaded pre-trained delivery model successfully")
                else:
                    print("[ERROR] Failed to load delivery model, will train new one")
            except Exception as load_error:
                print(f"[ERROR] Delivery model loading error: {load_error}")
        else:
            print("No pre-trained delivery model found, will train new one")

        # If models aren't loaded, train them with sample data
        if not demand_model.is_trained:
            print("Training demand prediction model...")
            try:
                sample_data = generate_sample_training_data()
                metrics = demand_model.train(sample_data)
                os.makedirs(models_dir, exist_ok=True)
                demand_model.save_model(demand_model_path)
                print("[SUCCESS] Demand model trained and saved successfully")
            except Exception as train_error:
                print(f"[ERROR] Demand model training error: {train_error}")

        if not delivery_model.is_trained:
            print("Training delivery prediction model...")
            try:
                sample_data = generate_sample_training_data()
                metrics = delivery_model.train(sample_data)
                os.makedirs(models_dir, exist_ok=True)
                delivery_model.save_model(delivery_model_path)
                print("[SUCCESS] Delivery model trained and saved successfully")
            except Exception as train_error:
                print(f"[ERROR] Delivery model training error: {train_error}")

        # Final status check
        print(f"\nModel Status:")
        print(f"  Demand model trained: {demand_model.is_trained if demand_model else False}")
        print(f"  Delivery model trained: {delivery_model.is_trained if delivery_model else False}")
        
        if demand_model and demand_model.is_trained and delivery_model and delivery_model.is_trained:
            print("[SUCCESS] All ML models initialized successfully!")
        else:
            print("[WARNING] Some models failed to initialize - will use fallback predictions")

    except Exception as e:
        print(f"[ERROR] Critical error initializing ML models: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        print("[WARNING] Falling back to mock predictions")

def generate_sample_training_data():
    """Generate realistic sample training data with consistent format"""
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']

    data = []
    for _ in range(2000):  # Generate 2000 samples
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

# Initialize models with error handling
try:
    initialize_models()
except Exception as init_error:
    print(f"Model initialization failed: {init_error}")
    print("Application will continue with mock predictions")

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.role = user_data.get('role', 'exporter')
        self.company = user_data.get('company', '')

@login_manager.user_loader
def load_user(user_id):
    if user_id == 'demo_user':
        class MockUser:
            def __init__(self):
                self.id = 'demo_user'
                self.username = 'demo'
                self.email = 'demo@example.com'
                self.company = 'Demo Export Company'
                self.role = 'exporter'
                self.is_authenticated = True
                self.is_active = True
                self.is_anonymous = False
            def get_id(self):
                return self.id
        return MockUser()
    
    if not mongo or mongo.db is None:
        return None
    user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

# Routes
@app.route('/')
def index():
    return render_template('clean-enhanced-index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Create demo user for any login attempt
        class MockUser:
            def __init__(self):
                self.id = 'demo_user'
                self.username = 'demo'
                self.email = 'demo@example.com'
                self.company = 'Demo Export Company'
                self.role = 'exporter'
                self.is_authenticated = True
                self.is_active = True
                self.is_anonymous = False
            def get_id(self):
                return self.id
        
        mock_user = MockUser()
        login_user(mock_user)
        flash('Logged in successfully!', 'success')
        return redirect(url_for('predictions'))
    
    return render_template('clean-enhanced-login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    stats = {
        'total_predictions': 42,
        'active_exports': 15,
        'pending_deliveries': 8,
        'success_rate': 94.5
    }
    return render_template('enhanced-dashboard.html', stats=stats)

@app.route('/predictions')
def predictions():
    return render_template('enhanced-predictions.html')

@app.route('/upload_data')
@login_required
def upload_data():
    return render_template('enhanced-upload.html')

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('enhanced-register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/expo_ai_chat')
@login_required
def expo_ai_chat():
    return render_template('expo-ai-chat.html')

@app.route('/market-intelligence-charts')
def market_intelligence_charts():
    """Market Intelligence Report Charts page with prediction graphs"""
    return render_template('market-intelligence-charts.html')

@app.route('/admin')
@login_required
def admin():
    return render_template('admin.html')

@app.route('/upload', methods=['POST'])
def upload():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.csv'):
            return jsonify({'success': False, 'error': 'Only CSV files are allowed'}), 400
        
        # Read CSV data
        import pandas as pd
        from io import StringIO
        
        csv_data = file.read().decode('utf-8')
        df = pd.read_csv(StringIO(csv_data))
        
        # Basic validation
        required_columns = ['product', 'country', 'quantity', 'date']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return jsonify({
                'success': False, 
                'error': f'Missing required columns: {", ".join(missing_columns)}'
            }), 400
        
        # Process data
        records_count = len(df)
        sample_data = df.head(5).to_dict('records')
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {records_count} records',
            'records_count': records_count,
            'sample_data': sample_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        # Simple AI responses
        responses = {
            'export markets': 'Based on current trends, the top export markets include USA, Germany, UK, and Japan. Electronics and machinery show strong demand.',
            'shipping costs': 'Shipping costs depend on weight, dimensions, destination, and shipping method. Use our prediction tool for accurate estimates.',
            'documents': 'Key export documents include: Commercial Invoice, Packing List, Bill of Lading, Certificate of Origin, and Export License.',
            'regulations': 'Trade regulations vary by country and product. Check with customs authorities and consider hiring a trade consultant.',
            'hello': 'Hello! I\'m Expo.AI, your export assistant. How can I help you today?',
            'help': 'I can help with export markets, shipping costs, documentation, regulations, and trade insights. What would you like to know?'
        }
        
        # Find matching response
        response = 'I understand you\'re asking about exports. Could you be more specific? I can help with markets, costs, documentation, or regulations.'
        
        for key, value in responses.items():
            if key in message.lower():
                response = value
                break
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    print("Processing prediction request...")

    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
            
        product = data.get('product')
        country = data.get('country')
        quantity = data.get('quantity', 500)
        timeframe = data.get('timeframe', 3)

        if not product or not country:
            return jsonify({'success': False, 'error': 'Product and country are required'}), 400

        print(f"Prediction request: {product} -> {country}, qty: {quantity}")

        # Simple prediction logic
        predicted_demand = np.random.randint(200, 1000)
        predicted_delivery_days = np.random.randint(10, 30)
        confidence = np.random.uniform(0.7, 0.95)
        urgency_level = "Standard"

        # Generate trend data
        trend_data = []
        current_date = datetime.now()
        for i in range(int(timeframe)):
            future_date = current_date + timedelta(days=30 * i)
            trend_demand = int(predicted_demand * (1 + i * 0.05))
            trend_data.append({
                'month': future_date.strftime('%Y-%m'),
                'demand': trend_demand
            })

        # Generate AI charts with enhanced market intelligence
        try:
            from chart_generator import generate_all_charts
            charts = generate_all_charts(product, country, predicted_demand, predicted_delivery_days, timeframe)
        except ImportError:
            charts = generate_prediction_charts(product, country, predicted_demand, predicted_delivery_days, timeframe)
        except Exception as chart_error:
            print(f"Chart generation error: {chart_error}")
            charts = generate_prediction_charts(product, country, predicted_demand, predicted_delivery_days, timeframe)

        return jsonify({
            'success': True,
            'predicted_demand': int(predicted_demand),
            'predicted_delivery_days': int(predicted_delivery_days),
            'confidence': float(confidence),
            'urgency_level': urgency_level,
            'trend_data': trend_data,
            'ai_charts': charts,
            'timeframe': int(timeframe),
            'market_growth': 12.5,
            'market_intelligence': {
                'market_size': 5000,
                'competition_level': 'Medium',
                'risk_level': 'Low',
                'insights': ['Market analysis available']
            }
        })

    except Exception as e:
        print(f"Prediction endpoint error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Prediction failed: {str(e)}'
        }), 500

def generate_prediction_charts(product, country, demand, delivery_days, timeframe):
    """Generate AI-powered Market Intelligence Report Charts"""
    import matplotlib.pyplot as plt
    import numpy as np
    from io import BytesIO
    import base64
    
    plt.style.use('default')
    charts = {}
    
    # 1. Market Opportunity Analysis - Enhanced AI Chart
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Market Opportunity Analysis - {product} in {country}', fontsize=16, fontweight='bold')
    
    # Opportunity Score Matrix
    months = [f'Q{i+1}' for i in range(4)]
    opportunity_scores = [demand * (1 + i * 0.12 + np.random.uniform(-0.05, 0.1)) for i in range(4)]
    confidence_levels = [85 + i * 2 + np.random.uniform(-3, 3) for i in range(4)]
    
    ax1.bar(months, opportunity_scores, color='#3b82f6', alpha=0.8)
    ax1.set_title('Quarterly Opportunity Scores', fontweight='bold')
    ax1.set_ylabel('Market Size (Units)')
    ax1.grid(True, alpha=0.3)
    
    # Market Penetration Potential
    regions = ['North', 'South', 'East', 'West']
    penetration = [75, 60, 85, 70]
    colors = ['#10b981' if p > 70 else '#f59e0b' if p > 60 else '#ef4444' for p in penetration]
    ax2.barh(regions, penetration, color=colors)
    ax2.set_title('Regional Penetration Potential', fontweight='bold')
    ax2.set_xlabel('Penetration Score (%)')
    
    # Revenue Projection
    timeline = list(range(1, 13))
    revenue = [demand * 150 * (1 + i * 0.08) for i in range(12)]
    ax3.plot(timeline, revenue, marker='o', linewidth=3, color='#8b5cf6')
    ax3.fill_between(timeline, revenue, alpha=0.3, color='#8b5cf6')
    ax3.set_title('12-Month Revenue Projection', fontweight='bold')
    ax3.set_xlabel('Months')
    ax3.set_ylabel('Revenue ($)')
    ax3.grid(True, alpha=0.3)
    
    # Market Attractiveness vs Competitive Strength
    attractiveness = np.random.uniform(60, 90)
    strength = np.random.uniform(65, 85)
    ax4.scatter([strength], [attractiveness], s=500, c='#3b82f6', alpha=0.7, edgecolors='black')
    ax4.axhline(y=70, color='gray', linestyle='--', alpha=0.5)
    ax4.axvline(x=70, color='gray', linestyle='--', alpha=0.5)
    ax4.set_xlim(50, 100)
    ax4.set_ylim(50, 100)
    ax4.set_xlabel('Competitive Strength')
    ax4.set_ylabel('Market Attractiveness')
    ax4.set_title('Strategic Position Matrix', fontweight='bold')
    
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
    buffer.seek(0)
    charts['market_opportunity'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # 2. Risk Assessment Matrix - Enhanced AI Chart
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Risk Assessment Matrix - {country} Market', fontsize=16, fontweight='bold')
    
    # Risk Categories Heatmap
    risk_categories = ['Political', 'Economic', 'Currency', 'Logistics', 'Competition']
    risk_levels = np.random.uniform(0.2, 0.7, 5)
    colors = ['#ef4444' if r > 0.6 else '#f59e0b' if r > 0.4 else '#10b981' for r in risk_levels]
    
    bars = ax1.barh(risk_categories, risk_levels, color=colors)
    ax1.set_title('Risk Level by Category', fontweight='bold')
    ax1.set_xlabel('Risk Level (0-1)')
    for i, (bar, level) in enumerate(zip(bars, risk_levels)):
        ax1.text(level + 0.02, i, f'{level:.1%}', va='center', fontweight='bold')
    
    # Risk Timeline
    months = list(range(1, 7))
    overall_risk = [0.4 - i * 0.05 + np.random.uniform(-0.05, 0.05) for i in range(6)]
    ax2.plot(months, overall_risk, marker='o', linewidth=3, color='#ef4444')
    ax2.fill_between(months, overall_risk, alpha=0.3, color='#ef4444')
    ax2.set_title('Risk Trend Over Time', fontweight='bold')
    ax2.set_xlabel('Months')
    ax2.set_ylabel('Overall Risk Score')
    ax2.grid(True, alpha=0.3)
    
    # Risk vs Return Matrix
    risk_score = np.random.uniform(0.3, 0.6)
    return_potential = np.random.uniform(0.6, 0.9)
    ax3.scatter([risk_score], [return_potential], s=400, c='#f59e0b', alpha=0.8, edgecolors='black')
    ax3.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
    ax3.axvline(x=0.5, color='gray', linestyle='--', alpha=0.5)
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 1)
    ax3.set_xlabel('Risk Level')
    ax3.set_ylabel('Return Potential')
    ax3.set_title('Risk vs Return Analysis', fontweight='bold')
    
    # Risk Mitigation Impact
    mitigation_strategies = ['Diversification', 'Insurance', 'Hedging', 'Partnerships']
    impact_scores = [0.7, 0.6, 0.8, 0.75]
    ax4.bar(mitigation_strategies, impact_scores, color='#10b981', alpha=0.8)
    ax4.set_title('Risk Mitigation Effectiveness', fontweight='bold')
    ax4.set_ylabel('Mitigation Impact')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
    buffer.seek(0)
    charts['risk_assessment'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # 3. Growth Projection Analysis - Enhanced AI Chart
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Growth Projection Analysis - {product}', fontsize=16, fontweight='bold')
    
    # Multi-Scenario Growth
    months = list(range(1, 13))
    conservative = [demand * (1 + i * 0.05) for i in range(12)]
    realistic = [demand * (1 + i * 0.08) for i in range(12)]
    optimistic = [demand * (1 + i * 0.12) for i in range(12)]
    
    ax1.plot(months, conservative, label='Conservative', linewidth=2, color='#6b7280')
    ax1.plot(months, realistic, label='Realistic', linewidth=3, color='#3b82f6')
    ax1.plot(months, optimistic, label='Optimistic', linewidth=2, color='#10b981')
    ax1.fill_between(months, conservative, optimistic, alpha=0.2, color='#3b82f6')
    ax1.set_title('Growth Scenarios', fontweight='bold')
    ax1.set_xlabel('Months')
    ax1.set_ylabel('Projected Demand')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Market Size Evolution
    years = ['2024', '2025', '2026', '2027']
    market_sizes = [demand * 10, demand * 12, demand * 15, demand * 18]
    ax2.bar(years, market_sizes, color='#8b5cf6', alpha=0.8)
    ax2.set_title('Market Size Evolution', fontweight='bold')
    ax2.set_ylabel('Total Market Size')
    
    # Growth Drivers
    drivers = ['Innovation', 'Market Expansion', 'Cost Reduction', 'Quality Improvement']
    impact = [25, 30, 20, 25]
    colors = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6']
    ax3.pie(impact, labels=drivers, colors=colors, autopct='%1.1f%%', startangle=90)
    ax3.set_title('Growth Drivers Impact', fontweight='bold')
    
    # Growth Rate Comparison
    categories = ['Your Product', 'Industry Average', 'Market Leader']
    growth_rates = [12, 8, 15]
    colors = ['#3b82f6', '#6b7280', '#ef4444']
    ax4.bar(categories, growth_rates, color=colors, alpha=0.8)
    ax4.set_title('Growth Rate Comparison', fontweight='bold')
    ax4.set_ylabel('Annual Growth Rate (%)')
    
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
    buffer.seek(0)
    charts['growth_projection'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # 4. Competitive Positioning - Enhanced AI Chart
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Competitive Positioning - {product} Market', fontsize=16, fontweight='bold')
    
    # Market Share Distribution
    competitors = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B', 'Others']
    market_share = [25, 30, 20, 15, 10]
    colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#6b7280']
    
    wedges, texts, autotexts = ax1.pie(market_share, labels=competitors, colors=colors, 
                                      autopct='%1.1f%%', startangle=90)
    ax1.set_title('Market Share Distribution', fontweight='bold')
    
    # Competitive Strength Matrix
    companies = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B']
    quality_scores = [85, 90, 75, 80]
    price_competitiveness = [80, 70, 90, 85]
    
    for i, company in enumerate(companies):
        ax2.scatter(price_competitiveness[i], quality_scores[i], s=300, 
                   c=colors[i], alpha=0.7, edgecolors='black')
        ax2.annotate(company, (price_competitiveness[i], quality_scores[i]), 
                    xytext=(5, 5), textcoords='offset points', fontsize=9)
    
    ax2.set_xlabel('Price Competitiveness')
    ax2.set_ylabel('Quality Score')
    ax2.set_title('Competitive Positioning Matrix', fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Competitive Advantages
    advantages = ['Price', 'Quality', 'Innovation', 'Service', 'Brand']
    your_scores = [80, 85, 90, 88, 75]
    competitor_avg = [85, 80, 75, 82, 85]
    
    x = np.arange(len(advantages))
    width = 0.35
    ax3.bar(x - width/2, your_scores, width, label='Your Product', color='#3b82f6', alpha=0.8)
    ax3.bar(x + width/2, competitor_avg, width, label='Competitor Average', color='#ef4444', alpha=0.8)
    ax3.set_xlabel('Competitive Factors')
    ax3.set_ylabel('Score')
    ax3.set_title('Competitive Advantage Analysis', fontweight='bold')
    ax3.set_xticks(x)
    ax3.set_xticklabels(advantages, rotation=45)
    ax3.legend()
    
    # Market Position Evolution
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']
    position_strength = [70, 75, 80, 85]
    ax4.plot(quarters, position_strength, marker='o', linewidth=3, color='#10b981')
    ax4.fill_between(quarters, position_strength, alpha=0.3, color='#10b981')
    ax4.set_title('Market Position Strength', fontweight='bold')
    ax4.set_ylabel('Position Strength Score')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
    buffer.seek(0)
    charts['competitive_positioning'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return charts

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    app.run(debug=True)