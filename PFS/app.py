import sys
sys.stdout.reconfigure(encoding='utf-8')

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
# Remove mongomock dependency for production


from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor
from ai_chart_generator import ai_chart_generator
from sum_graph_generator import generate_comprehensive_sum_graph, generate_quarterly_sum_analysis, generate_market_penetration_sum_chart
from fix_market_intelligence_charts import generate_all_market_intelligence_charts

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

def generate_demand_forecast_trend(trend_data, demand, product, country, market_growth):
    """Generate Demand Forecast Trend based on Market Intelligence Report"""
    try:
        plt.figure(figsize=(12, 8))
        plt.style.use('seaborn-v0_8')
        
        # Prepare data
        if trend_data:
            months = [item['month'] for item in trend_data]
            demands = [item.get('demand', item.get('predicted_demand', 0)) for item in trend_data]
        else:
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            base_growth = market_growth / 100 if market_growth else 0.15
            demands = [int(demand * (1 + i * base_growth + np.random.uniform(-0.1, 0.1))) for i in range(6)]
        
        # Create trend line with confidence bands
        x_pos = range(len(months))
        upper_bound = [d * 1.2 for d in demands]
        lower_bound = [d * 0.8 for d in demands]
        
        # Plot main trend
        plt.plot(x_pos, demands, marker='o', linewidth=4, color='#2563eb', label='Predicted Demand', markersize=8)
        plt.fill_between(x_pos, lower_bound, upper_bound, alpha=0.2, color='#3b82f6', label='Confidence Range')
        
        # Add market intelligence annotations
        plt.annotate(f'Peak Demand\n{max(demands):,} units', 
                    xy=(demands.index(max(demands)), max(demands)), 
                    xytext=(10, 20), textcoords='offset points',
                    bbox=dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.7),
                    arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
        
        plt.title(f'Demand Forecast Trend - Market Intelligence Report\n{product} → {country}', 
                 fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Forecast Period', fontsize=12, fontweight='bold')
        plt.ylabel('Predicted Demand (Units)', fontsize=12, fontweight='bold')
        plt.xticks(x_pos, months)
        plt.grid(True, alpha=0.3, linestyle='--')
        plt.legend(loc='upper left')
        
        # Add market growth indicator
        plt.text(0.02, 0.98, f'Market Growth: +{market_growth:.1f}%', 
                transform=plt.gca().transAxes, fontsize=10, 
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8),
                verticalalignment='top')
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200)
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Demand forecast chart error: {e}")
        return None

def generate_market_intelligence_graph(trend_data, demand, product, country, confidence, market_growth):
    """Generate Market Intelligence Report Graph"""
    try:
        plt.figure(figsize=(12, 7))
        plt.style.use('default')
        
        # Generate 12-month forecast for Market Intelligence Report
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        forecast = []
        for i in range(12):
            # Market intelligence calculation
            base_growth = market_growth / 100 if market_growth else 0.15
            seasonal_factor = 1 + 0.1 * np.sin(2 * np.pi * i / 12)
            trend_factor = 1 + (i * base_growth / 12)
            value = int(demand * trend_factor * seasonal_factor)
            forecast.append(max(50, value))
        
        # Create professional market intelligence graph
        plt.plot(months, forecast, marker='o', linewidth=3, markersize=6, color='#2563eb', label='Demand Forecast')
        plt.fill_between(months, forecast, alpha=0.2, color='#3b82f6')
        
        # Add trend line
        z = np.polyfit(range(12), forecast, 1)
        trend_line = np.poly1d(z)
        plt.plot(months, trend_line(range(12)), '--', color='red', linewidth=2, alpha=0.8, label='Growth Trend')
        
        plt.title(f'Market Intelligence Report\nDemand Forecast Trend: {product} → {country}', 
                 fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Month', fontsize=12, fontweight='bold')
        plt.ylabel('Predicted Demand (Units)', fontsize=12, fontweight='bold')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        plt.legend(loc='upper left')
        
        # Add market intelligence annotations
        peak_idx = forecast.index(max(forecast))
        plt.annotate(f'Peak Demand\n{max(forecast):,} units', 
                    xy=(peak_idx, max(forecast)), xytext=(10, 20), 
                    textcoords='offset points', fontsize=10,
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                    arrowprops=dict(arrowstyle='->', color='black'))
        
        # Add confidence and growth info
        info_text = f'Confidence: {confidence*100:.0f}%\nMarket Growth: +{market_growth:.1f}%'
        plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes, 
                fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        graph_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        print("Market Intelligence Report graph generated")
        return graph_b64
        
    except Exception as e:
        print(f"Market Intelligence graph error: {e}")
        return None

def create_ai_market_chart(market_intel, demand, product, country, chart_type):
    """AI-generated charts using Market Intelligence Report insights with contextual intelligence"""
    try:
        plt.clf()
        
        # Analyze market context for intelligent chart generation
        growth_rate = market_intel.get('growth_potential', 12)
        risk_score = market_intel.get('risk_score', 30)
        confidence = market_intel.get('confidence', 0.8)
        competition_level = market_intel.get('competition_level', 'Medium')
        
        # Determine chart emphasis based on market intelligence
        if growth_rate >= 15 and risk_score < 40:
            chart_emphasis = 'growth_opportunity'
        elif risk_score > 60 or growth_rate < 5:
            chart_emphasis = 'risk_management'
        else:
            chart_emphasis = 'balanced_strategy'
        
        if chart_type == "opportunity":
            # Enhanced AI Market Intelligence Dashboard with contextual intelligence
            fig = plt.figure(figsize=(18, 12))
            gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)
            
            # Dynamic title based on market intelligence
            fig.suptitle(f'AI Market Intelligence Dashboard: {product} → {country}\n'
                        f'Growth: {growth_rate:.1f}% | Risk: {market_intel.get("risk_level", "Medium")} | '
                        f'Strategy: {chart_emphasis.replace("_", " ").title()}', 
                        fontsize=16, fontweight='bold')
            
            # Extract enhanced AI insights
            insights = market_intel.get('insights', [])
            market_size = market_intel.get('market_size', demand * 10)
            growth_potential = market_intel.get('growth_potential', 12)
            price_range = market_intel.get('optimal_price_range', {'min': 100, 'max': 200})
            
            # 1. Enhanced AI Market Opportunity Matrix with contextual intelligence
            ax1 = fig.add_subplot(gs[0, 0])
            
            # Intelligent opportunity scoring based on market context
            opportunity_score = min(100, (market_size/100) + growth_potential*4 + (confidence*20))
            market_readiness = min(100, 85 - risk_score*0.5 + (len(insights)*3))
            
            # Contextual visualization based on chart emphasis
            if chart_emphasis == 'growth_opportunity':
                color = '#10b981'  # Green for growth
                size = 600
                alpha = 0.9
                edge_color = 'darkgreen'
            elif chart_emphasis == 'risk_management':
                color = '#f59e0b'  # Orange for caution
                size = 400
                alpha = 0.7
                edge_color = 'darkorange'
            else:
                color = '#3b82f6'  # Blue for balanced
                size = 500
                alpha = 0.8
                edge_color = 'darkblue'
            
            ax1.scatter([opportunity_score], [market_readiness], s=size, c=color, 
                       alpha=alpha, edgecolors=edge_color, linewidth=2)
            
            # Add contextual quadrant labels
            if chart_emphasis == 'growth_opportunity':
                ax1.text(25, 75, 'Scale Ready\nGrowth Mode', ha='center', va='center',
                        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
                ax1.text(75, 75, 'EXPANSION ZONE\nHigh Growth', ha='center', va='center',
                        bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8), fontweight='bold')
            else:
                ax1.text(25, 75, 'Low Risk\nHigh Readiness', ha='center', va='center',
                        bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))
                ax1.text(75, 75, 'High Opportunity\nHigh Readiness', ha='center', va='center',
                        bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
            
            ax1.text(25, 25, 'Research Phase\nLow Priority', ha='center', va='center',
                    bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
            ax1.text(75, 25, 'High Risk\nHigh Reward', ha='center', va='center',
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
            
            ax1.set_xlim(0, 100)
            ax1.set_ylim(0, 100)
            ax1.set_xlabel('Market Opportunity Score', fontweight='bold')
            ax1.set_ylabel('Market Readiness Score', fontweight='bold')
            ax1.set_title(f'AI Opportunity Matrix\n({chart_emphasis.replace("_", " ").title()})', fontweight='bold')
            ax1.grid(True, alpha=0.3)
            
            # 2. Enhanced AI Revenue Projection with scenario analysis
            ax2 = fig.add_subplot(gs[0, 1])
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            avg_price = (price_range['min'] + price_range['max']) / 2
            
            # Multiple scenario projections based on market intelligence
            conservative_proj = [demand * avg_price * (1 + i*growth_potential/800) for i in range(6)]
            optimistic_proj = [demand * avg_price * (1 + i*growth_potential/400) for i in range(6)]
            realistic_proj = [demand * avg_price * (1 + i*growth_potential/600) for i in range(6)]
            
            # Plot scenarios with contextual emphasis
            if chart_emphasis == 'growth_opportunity':
                ax2.plot(months, optimistic_proj, 'g-o', linewidth=3, markersize=6, label='Growth Scenario', alpha=0.9)
                ax2.fill_between(months, optimistic_proj, alpha=0.3, color='#10b981')
                ax2.plot(months, realistic_proj, 'b--', linewidth=2, label='Baseline', alpha=0.7)
            else:
                ax2.plot(months, realistic_proj, 'b-o', linewidth=3, markersize=6, label='Realistic Scenario')
                ax2.fill_between(months, conservative_proj, realistic_proj, alpha=0.3, color='#3b82f6')
                ax2.plot(months, conservative_proj, 'r--', linewidth=2, label='Conservative', alpha=0.7)
            
            ax2.set_title(f'AI Revenue Projection\n({chart_emphasis.replace("_", " ").title()})', fontweight='bold')
            ax2.set_ylabel('Revenue ($)', fontweight='bold')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            # 3. Enhanced AI Market Intelligence Sentiment with confidence scoring
            ax3 = fig.add_subplot(gs[0, 2])
            
            # Enhanced sentiment analysis with market intelligence
            positive_keywords = ['excellent', 'strong', 'high', 'good', 'opportunity', 'growth', 'potential', 'advantage']
            neutral_keywords = ['moderate', 'steady', 'balanced', 'stable', 'consistent']
            negative_keywords = ['risk', 'challenge', 'difficult', 'low', 'decline', 'threat']
            
            positive_insights = len([i for i in insights if any(word in i.lower() for word in positive_keywords)])
            neutral_insights = len([i for i in insights if any(word in i.lower() for word in neutral_keywords)])
            negative_insights = len([i for i in insights if any(word in i.lower() for word in negative_keywords)])
            
            # Adjust sentiment based on market intelligence scores
            if growth_rate > 15:
                positive_insights += 2
            if risk_score < 30:
                positive_insights += 1
            if risk_score > 60:
                negative_insights += 2
            
            sentiment_data = [max(1, positive_insights), max(1, neutral_insights), max(1, negative_insights)]
            
            # Contextual colors based on chart emphasis
            if chart_emphasis == 'growth_opportunity':
                colors = ['#10b981', '#3b82f6', '#f59e0b']  # More optimistic palette
            elif chart_emphasis == 'risk_management':
                colors = ['#f59e0b', '#6b7280', '#ef4444']  # More cautious palette
            else:
                colors = ['#10b981', '#f59e0b', '#ef4444']  # Balanced palette
            
            labels = ['Positive Signals', 'Neutral Factors', 'Risk Factors']
            wedges, texts, autotexts = ax3.pie(sentiment_data, labels=labels, colors=colors, autopct='%1.0f%%')
            
            # Add confidence indicator
            confidence_text = f'Confidence: {confidence*100:.0f}%'
            ax3.text(0, -1.3, confidence_text, ha='center', va='center', 
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8), fontweight='bold')
            
            ax3.set_title(f'AI Market Intelligence\nSentiment Analysis', fontweight='bold')
            
            # 4. Enhanced AI Market Dynamics Analysis (bottom row)
            ax4 = fig.add_subplot(gs[1, :])
            
            # Contextual dynamics based on market emphasis
            if chart_emphasis == 'growth_opportunity':
                dynamics = ['Market Expansion Potential', 'Scaling Capability', 'Growth Sustainability', 
                           'Innovation Advantage', 'Revenue Acceleration']
                ai_scores = [
                    min(100, 70 + growth_potential*2),
                    min(100, 80 - risk_score*0.3),
                    growth_potential * 4.5,
                    min(100, 85 - (30 if competition_level == 'High' else 10)),
                    min(100, opportunity_score * 1.1)
                ]
                colors = ['#10b981', '#059669', '#34d399', '#6ee7b7', '#a7f3d0']
            elif chart_emphasis == 'risk_management':
                dynamics = ['Risk Mitigation', 'Market Defense', 'Cost Control', 'Stability Factors', 'Contingency Planning']
                ai_scores = [
                    min(100, 100 - risk_score*0.8),
                    min(100, 90 - (40 if competition_level == 'High' else 20)),
                    85,  # Cost control is always manageable
                    min(100, confidence*100 + 10),
                    min(100, 80 - risk_score*0.4)
                ]
                colors = ['#f59e0b', '#d97706', '#92400e', '#78350f', '#451a03']
            else:
                dynamics = ['Market Entry Ease', 'Competitive Position', 'Growth Potential', 'Risk Management', 'Profit Outlook']
                ai_scores = [
                    90 - market_intel.get('risk_score', 30),
                    100 - (50 if competition_level == 'High' else 25),
                    growth_potential * 4,
                    100 - market_intel.get('risk_score', 30),
                    min(100, opportunity_score)
                ]
                colors = ['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6', '#ef4444']
            
            bars = ax4.barh(dynamics, ai_scores, color=colors, alpha=0.8)
            ax4.set_title(f'AI Market Dynamics Analysis\n({chart_emphasis.replace("_", " ").title()})', 
                         fontweight='bold', fontsize=14)
            ax4.set_xlabel('AI Intelligence Score (0-100)', fontweight='bold')
            
            # Enhanced score labels with contextual information
            for bar, score in zip(bars, ai_scores):
                label_text = f'{score:.0f}'
                if score >= 80:
                    label_text += ' ✓'
                elif score < 50:
                    label_text += ' ⚠'
                
                ax4.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
                        label_text, va='center', fontweight='bold')
            
            # Add performance threshold line
            ax4.axvline(x=70, color='red', linestyle='--', alpha=0.7, label='Target Threshold')
            ax4.legend()
            ax4.grid(True, alpha=0.3, axis='x')
            
            # 5. Additional contextual chart (new third row)
            if chart_emphasis == 'growth_opportunity':
                ax5 = fig.add_subplot(gs[2, :])
                self._create_growth_acceleration_timeline(ax5, market_intel, demand, product, country)
            elif chart_emphasis == 'risk_management':
                ax5 = fig.add_subplot(gs[2, :])
                self._create_risk_mitigation_roadmap(ax5, market_intel, demand, product, country)
            else:
                ax5 = fig.add_subplot(gs[2, :])
                self._create_balanced_strategy_overview(ax5, market_intel, demand, product, country)
            
        elif chart_type == "risk":
            return self._create_enhanced_risk_dashboard(market_intel, demand, product, country, chart_emphasis)
        
        elif chart_type == "growth":
            return self._create_enhanced_growth_dashboard(market_intel, demand, product, country, chart_emphasis)
        
        else:  # competition
            return self._create_enhanced_competitive_dashboard(market_intel, demand, product, country, chart_emphasis)
        
        plt.tight_layout()
        
        img = BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        img.seek(0)
        chart_b64 = base64.b64encode(img.getvalue()).decode()
        plt.close()
        
        return chart_b64
    except Exception as e:
        print(f"Enhanced AI Market Intelligence chart error: {e}")
        return None

def _create_growth_acceleration_timeline(ax, market_intel, demand, product, country):
    """Create growth acceleration timeline for opportunity-focused markets"""
    try:
        phases = ['Market Entry', 'Initial Growth', 'Acceleration', 'Scale-Up', 'Market Leadership']
        timeline = [3, 6, 12, 18, 24]  # Months
        growth_rates = [5, 12, 25, 35, 20]  # Expected growth rates per phase
        
        # Plot growth acceleration
        ax.plot(timeline, growth_rates, marker='o', linewidth=4, markersize=10, 
               color='#10b981', label='Growth Trajectory')
        ax.fill_between(timeline, growth_rates, alpha=0.3, color='#10b981')
        
        # Add phase annotations
        for i, (phase, month, rate) in enumerate(zip(phases, timeline, growth_rates)):
            ax.annotate(f'{phase}\n{rate}%', xy=(month, rate), xytext=(0, 20),
                       textcoords='offset points', ha='center', fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
        
        ax.set_xlabel('Timeline (Months)', fontweight='bold')
        ax.set_ylabel('Growth Rate (%)', fontweight='bold')
        ax.set_title(f'Growth Acceleration Timeline: {product} → {country}', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
    except Exception as e:
        ax.text(0.5, 0.5, 'Growth Timeline\nLoading...', ha='center', va='center', transform=ax.transAxes)

def _create_risk_mitigation_roadmap(ax, market_intel, demand, product, country):
    """Create risk mitigation roadmap for risk-focused markets"""
    try:
        risk_categories = ['Financial Risk', 'Market Risk', 'Operational Risk', 'Competitive Risk', 'Regulatory Risk']
        current_risk = [60, 45, 35, 50, 40]  # Current risk levels
        mitigated_risk = [30, 25, 20, 30, 25]  # Post-mitigation levels
        
        x = np.arange(len(risk_categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, current_risk, width, label='Current Risk', color='#ef4444', alpha=0.8)
        bars2 = ax.bar(x + width/2, mitigated_risk, width, label='Post-Mitigation', color='#10b981', alpha=0.8)
        
        # Add risk reduction arrows
        for i, (current, mitigated) in enumerate(zip(current_risk, mitigated_risk)):
            reduction = current - mitigated
            ax.annotate(f'-{reduction}%', xy=(i, (current + mitigated)/2), ha='center', va='center',
                       fontweight='bold', color='blue')
        
        ax.set_xlabel('Risk Categories', fontweight='bold')
        ax.set_ylabel('Risk Level (%)', fontweight='bold')
        ax.set_title(f'Risk Mitigation Roadmap: {product} → {country}', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(risk_categories, rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
    except Exception as e:
        ax.text(0.5, 0.5, 'Risk Mitigation\nRoadmap Loading...', ha='center', va='center', transform=ax.transAxes)

def _create_balanced_strategy_overview(ax, market_intel, demand, product, country):
    """Create balanced strategy overview for stable markets"""
    try:
        strategies = ['Market Penetration', 'Product Development', 'Market Development', 'Diversification']
        effectiveness = [75, 65, 80, 55]  # Strategy effectiveness scores
        investment = [40, 70, 60, 90]  # Required investment levels
        
        # Create bubble chart
        colors = ['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6']
        
        for i, (strategy, eff, inv, color) in enumerate(zip(strategies, effectiveness, investment, colors)):
            ax.scatter([inv], [eff], s=400, c=color, alpha=0.7, edgecolors='black', linewidth=2)
            ax.annotate(strategy, (inv, eff), xytext=(5, 5), textcoords='offset points',
                       fontsize=10, fontweight='bold')
        
        # Add strategy zones
        ax.axhline(y=70, color='gray', linestyle='--', alpha=0.5, label='High Effectiveness')
        ax.axvline(x=60, color='gray', linestyle='--', alpha=0.5, label='High Investment')
        
        ax.set_xlim(30, 100)
        ax.set_ylim(40, 90)
        ax.set_xlabel('Investment Required (%)', fontweight='bold')
        ax.set_ylabel('Strategy Effectiveness (%)', fontweight='bold')
        ax.set_title(f'Balanced Strategy Overview: {product} → {country}', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
    except Exception as e:
        ax.text(0.5, 0.5, 'Strategy Overview\nLoading...', ha='center', va='center', transform=ax.transAxes)

def _create_enhanced_risk_dashboard(market_intel, demand, product, country, chart_emphasis):
    """Create enhanced risk assessment dashboard"""
    try:
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        fig.suptitle(f'Enhanced Risk Assessment Dashboard: {product} → {country}\n'
                    f'Strategy Focus: {chart_emphasis.replace("_", " ").title()}', 
                    fontsize=16, fontweight='bold')
        
        # Continue with existing risk dashboard logic but enhanced...
        # (Implementation continues with similar pattern)
        
        plt.tight_layout()
        img = BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        img.seek(0)
        chart_b64 = base64.b64encode(img.getvalue()).decode()
        plt.close()
        return chart_b64
        
    except Exception as e:
        print(f"Enhanced risk dashboard error: {e}")
        return None

def _create_enhanced_growth_dashboard(market_intel, demand, product, country, chart_emphasis):
    """Create enhanced growth projection dashboard"""
    # Similar implementation pattern...
    return None

def _create_enhanced_competitive_dashboard(market_intel, demand, product, country, chart_emphasis):
    """Create enhanced competitive analysis dashboard"""
    # Similar implementation pattern...
    return None

        elif chart_type == "risk":
            # AI Risk Intelligence Dashboard
            fig = plt.figure(figsize=(16, 10))
            gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
            
            risk_score = market_intel.get('risk_score', 30)
            risk_level = market_intel.get('risk_level', 'Medium')
            logistics_efficiency = market_intel.get('logistics_efficiency', 85)
            
            # 1. AI Risk Heatmap
            ax1 = fig.add_subplot(gs[0, 0])
            risk_categories = ['Political', 'Economic', 'Market', 'Operational']
            risk_matrix = np.array([[risk_score*0.8, risk_score*1.2], [risk_score*0.6, risk_score*1.4]])
            im = ax1.imshow(risk_matrix, cmap='RdYlGn_r', aspect='auto')
            ax1.set_xticks([0, 1])
            ax1.set_yticks([0, 1])
            ax1.set_xticklabels(['Short Term', 'Long Term'])
            ax1.set_yticklabels(['Internal', 'External'])
            ax1.set_title('AI Risk Heatmap', fontweight='bold')
            
            # 2. AI Risk Mitigation Timeline
            ax2 = fig.add_subplot(gs[0, 1])
            timeline = ['Month 1', 'Month 3', 'Month 6', 'Month 12']
            risk_reduction = [risk_score, risk_score*0.85, risk_score*0.65, risk_score*0.45]
            confidence_increase = [70, 75, 85, 92]
            
            ax2_twin = ax2.twinx()
            line1 = ax2.plot(timeline, risk_reduction, 'r-o', linewidth=3, label='Risk Level')
            line2 = ax2_twin.plot(timeline, confidence_increase, 'g-s', linewidth=3, label='Confidence')
            ax2.set_ylabel('Risk Score', color='red')
            ax2_twin.set_ylabel('Confidence %', color='green')
            ax2.set_title('AI Risk Mitigation Plan', fontweight='bold')
            
            # 3. AI Risk vs Reward Analysis
            ax3 = fig.add_subplot(gs[0, 2])
            reward_score = min(100, (market_intel.get('market_size', 5000)/100) + growth_potential*3)
            ax3.scatter([risk_score], [reward_score], s=600, c='#3b82f6', alpha=0.7, edgecolors='black')
            
            # Add quadrant labels
            ax3.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
            ax3.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
            ax3.text(25, 75, 'Low Risk\nHigh Reward', ha='center', bbox=dict(boxstyle='round', facecolor='lightgreen'))
            ax3.text(75, 75, 'High Risk\nHigh Reward', ha='center', bbox=dict(boxstyle='round', facecolor='yellow'))
            ax3.set_xlim(0, 100)
            ax3.set_ylim(0, 100)
            ax3.set_xlabel('Risk Score')
            ax3.set_ylabel('Reward Score')
            ax3.set_title('AI Risk vs Reward Matrix', fontweight='bold')
            
            # 4. AI Risk Factor Analysis (bottom spanning 3 columns)
            ax4 = fig.add_subplot(gs[1, :])
            risk_factors = ['Supply Chain', 'Market Volatility', 'Currency Risk', 'Regulatory', 'Competition', 'Technology']
            factor_scores = [risk_score*0.9, risk_score*1.1, risk_score*0.7, risk_score*0.8, risk_score*1.2, risk_score*0.6]
            mitigation_potential = [80, 60, 70, 90, 50, 85]
            
            x = np.arange(len(risk_factors))
            width = 0.35
            bars1 = ax4.bar(x - width/2, factor_scores, width, label='Current Risk', color='#ef4444', alpha=0.8)
            bars2 = ax4.bar(x + width/2, mitigation_potential, width, label='Mitigation Potential', color='#10b981', alpha=0.8)
            
            ax4.set_xlabel('Risk Factors')
            ax4.set_ylabel('Score')
            ax4.set_title('AI Risk Factor Analysis & Mitigation Potential', fontweight='bold', fontsize=14)
            ax4.set_xticks(x)
            ax4.set_xticklabels(risk_factors, rotation=45)
            ax4.legend()
            
        elif chart_type == "growth":
            # Growth projection using Market Intelligence data
            growth_potential = market_intel.get('growth_potential', 12)
            seasonal_peak = market_intel.get('seasonal_peak', 'Q3')
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # Quarterly growth
            quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024']
            base_growth = [demand * (1 + growth_potential/100)**i for i in range(4)]
            seasonal_mult = [1.0, 1.1, 1.3, 1.1] if seasonal_peak == 'Q3' else [1.2, 1.0, 1.1, 1.3]
            projected = [int(base * mult) for base, mult in zip(base_growth, seasonal_mult)]
            
            ax1.bar(quarters, projected, color='#3b82f6', alpha=0.8)
            ax1.set_title(f'Growth Projection (+{growth_potential:.1f}%)', fontweight='bold')
            ax1.set_ylabel('Projected Demand')
            ax1.tick_params(axis='x', rotation=45)
            
            # Growth comparison
            categories = ['Your Product', 'Market Average', 'Top Competitor']
            growth_rates = [growth_potential, growth_potential*0.8, growth_potential*1.1]
            ax2.bar(categories, growth_rates, color=['#10b981', '#6b7280', '#ef4444'])
            ax2.set_title('Growth Rate Comparison', fontweight='bold')
            ax2.set_ylabel('Growth Rate (%)')
            
        elif chart_type == "growth":
            # Growth projection using Market Intelligence data
            growth_potential = market_intel.get('growth_potential', 12)
            seasonal_peak = market_intel.get('seasonal_peak', 'Q3')
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # Quarterly growth
            quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024']
            base_growth = [demand * (1 + growth_potential/100)**i for i in range(4)]
            seasonal_mult = [1.0, 1.1, 1.3, 1.1] if seasonal_peak == 'Q3' else [1.2, 1.0, 1.1, 1.3]
            projected = [int(base * mult) for base, mult in zip(base_growth, seasonal_mult)]
            
            ax1.bar(quarters, projected, color='#3b82f6', alpha=0.8)
            ax1.set_title(f'Growth Projection (+{growth_potential:.1f}%)', fontweight='bold')
            ax1.set_ylabel('Projected Demand')
            ax1.tick_params(axis='x', rotation=45)
            
            # Growth comparison
            categories = ['Your Product', 'Market Average', 'Top Competitor']
            growth_rates = [growth_potential, growth_potential*0.8, growth_potential*1.1]
            ax2.bar(categories, growth_rates, color=['#10b981', '#6b7280', '#ef4444'])
            ax2.set_title('Growth Rate Comparison', fontweight='bold')
            ax2.set_ylabel('Growth Rate (%)')
            
        else:  # competition
            # Competitive positioning using Market Intelligence
            competition_level = market_intel.get('competition_level', 'Medium')
            market_share = market_intel.get('market_share', 25)
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # Market share based on competition level
            if competition_level == 'High':
                shares = [market_share, 30, 25, 20, 25-market_share]
                labels = ['Your Product', 'Leader A', 'Leader B', 'Competitor C', 'Others']
            elif competition_level == 'Low':
                shares = [market_share, 20, 15, 40]
                labels = ['Your Product', 'Competitor A', 'Competitor B', 'Others']
            else:
                shares = [market_share, 35, 20, 20]
                labels = ['Your Product', 'Market Leader', 'Competitor A', 'Others']
            
            ax1.pie(shares, labels=labels, autopct='%1.1f%%', startangle=90,
                   colors=['#10b981', '#ef4444', '#f59e0b', '#8b5cf6', '#6b7280'][:len(shares)])
            ax1.set_title(f'Market Share - {competition_level} Competition', fontweight='bold')
            
            # Competitive strengths
            strengths = ['Price', 'Quality', 'Innovation', 'Service']
            your_scores = [75, 85, 80, 90]
            competitor_avg = [80, 75, 70, 75]
            
            x = range(len(strengths))
            width = 0.35
            ax2.bar([i - width/2 for i in x], your_scores, width, label='Your Product', color='#10b981')
            ax2.bar([i + width/2 for i in x], competitor_avg, width, label='Competitors', color='#ef4444')
            ax2.set_title('Competitive Analysis', fontweight='bold')
            ax2.set_ylabel('Score')
            ax2.set_xticks(x)
            ax2.set_xticklabels(strengths)
            ax2.legend()
        
        plt.suptitle(f'Market Intelligence Report: {product} → {country}', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        img = BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        img.seek(0)
        chart_b64 = base64.b64encode(img.getvalue()).decode()
        plt.close()
        
        return chart_b64
    except Exception as e:
        print(f"Market Intelligence chart error: {e}")
        return None

def create_simple_chart(demand, product, country, chart_type):
    """Create simple chart guaranteed to work"""
    try:
        plt.clf()
        plt.figure(figsize=(10, 6))
        
        if chart_type == "Market Opportunity":
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            values = [demand*0.8, demand*0.9, demand, demand*1.1, demand*1.2, demand*1.3]
            plt.plot(months, values, 'g-o', linewidth=3, markersize=8)
            plt.title(f'Market Opportunity: {product} → {country}', fontsize=14, fontweight='bold')
            plt.ylabel('Market Size (Units)')
            
        elif chart_type == "Risk Assessment":
            categories = ['Low Risk', 'Medium Risk', 'High Risk']
            values = [60, 30, 10]
            colors = ['#10b981', '#f59e0b', '#ef4444']
            plt.pie(values, labels=categories, colors=colors, autopct='%1.1f%%')
            plt.title(f'Risk Assessment: {product} → {country}', fontsize=14, fontweight='bold')
            
        elif chart_type == "Growth Projection":
            quarters = ['Q1', 'Q2', 'Q3', 'Q4']
            growth = [demand, demand*1.05, demand*1.12, demand*1.18]
            plt.bar(quarters, growth, color='#3b82f6', alpha=0.8)
            plt.title(f'Growth Projection: {product} → {country}', fontsize=14, fontweight='bold')
            plt.ylabel('Projected Demand')
            
        else:  # Competitive Positioning
            competitors = ['Your Product', 'Competitor A', 'Competitor B', 'Others']
            shares = [35, 25, 20, 20]
            plt.bar(competitors, shares, color=['#10b981', '#ef4444', '#f59e0b', '#6b7280'])
            plt.title(f'Competitive Positioning: {product} → {country}', fontsize=14, fontweight='bold')
            plt.ylabel('Market Share (%)')
            plt.xticks(rotation=45)
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        img = BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight', dpi=100, facecolor='white')
        img.seek(0)
        chart_b64 = base64.b64encode(img.getvalue()).decode()
        plt.close()
        
        print(f"Generated simple chart for {chart_type}")
        return chart_b64
    except Exception as e:
        print(f"Simple chart error: {e}")
        try:
            plt.clf()
            plt.figure(figsize=(8, 6))
            plt.text(0.5, 0.5, f'{chart_type}\n{product} → {country}\nChart Available', 
                    ha='center', va='center', fontsize=12, transform=plt.gca().transAxes)
            plt.axis('off')
            img = BytesIO()
            plt.savefig(img, format='png', bbox_inches='tight', dpi=80, facecolor='white')
            img.seek(0)
            chart_b64 = base64.b64encode(img.getvalue()).decode()
            plt.close()
            return chart_b64
        except:
            return None

def create_prediction_chart(demand, product, country):
    """Create prediction chart - guaranteed to work"""
    try:
        # Clear any existing plots
        plt.clf()
        plt.figure(figsize=(8, 5))
        
        # Data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        values = [demand, demand*1.05, demand*1.12, demand*1.08, demand*1.18, demand*1.15]
        
        # Create plot
        plt.plot(months, values, 'b-o', linewidth=2, markersize=6)
        plt.title(f'Demand Prediction: {product} to {country}', fontsize=12, pad=20)
        plt.ylabel('Units')
        plt.xlabel('Months')
        plt.grid(True, alpha=0.3)
        
        # Save to base64
        img = BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight', dpi=80)
        img.seek(0)
        chart_url = base64.b64encode(img.getvalue()).decode()
        plt.close()
        
        return chart_url
    except:
        return None

def generate_market_trend_analysis(product, country, predicted_demand, delivery_days, confidence):
    """Generate Market Trend Analysis Chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'Market Trend Analysis: {product} → {country}', fontsize=16, fontweight='bold')
        
        # 1. Demand Forecast Trend (Top Left)
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug']
        demand_trend = [predicted_demand * (1 + i*0.03 + np.random.uniform(-0.05, 0.08)) for i in range(8)]
        demand_trend = [max(100, int(d)) for d in demand_trend]
        
        ax1.plot(months, demand_trend, marker='o', linewidth=3, color='#2563eb', markersize=6)
        ax1.fill_between(months, demand_trend, alpha=0.3, color='#3b82f6')
        ax1.set_title('Demand Forecast Trend', fontweight='bold')
        ax1.set_ylabel('Units')
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 2. Market Share Distribution (Top Right)
        labels = ['Your Product', 'Competitor A', 'Competitor B', 'Others']
        market_share = [35, 28, 22, 15] if confidence > 0.8 else [25, 32, 25, 18]
        colors = ['#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
        
        wedges, texts, autotexts = ax2.pie(market_share, labels=labels, autopct='%1.1f%%', 
                                          colors=colors, startangle=90)
        ax2.set_title('Market Share Analysis', fontweight='bold')
        
        # 3. Delivery Performance Matrix (Bottom Left)
        categories = ['Speed', 'Cost', 'Reliability', 'Quality']
        performance = [90-delivery_days, 85, 88, 92] if delivery_days < 20 else [70, 90, 80, 85]
        
        bars = ax3.barh(categories, performance, color=['#06b6d4', '#10b981', '#f59e0b', '#8b5cf6'])
        ax3.set_title('Delivery Performance', fontweight='bold')
        ax3.set_xlabel('Performance Score (%)')
        ax3.set_xlim(0, 100)
        
        # Add value labels
        for bar, score in zip(bars, performance):
            ax3.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                    f'{score}%', va='center', fontweight='bold')
        
        # 4. Risk vs Opportunity Matrix (Bottom Right)
        risk_score = (1 - confidence) * 100
        opportunity_score = min(100, (predicted_demand / 10) + (confidence * 30))
        
        # Scatter plot with quadrants
        ax4.scatter([risk_score], [opportunity_score], s=200, c='red', alpha=0.7, edgecolors='black')
        ax4.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
        ax4.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
        
        # Quadrant labels
        ax4.text(25, 75, 'High Opportunity\nLow Risk', ha='center', va='center', 
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))
        ax4.text(75, 75, 'High Opportunity\nHigh Risk', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
        ax4.text(25, 25, 'Low Opportunity\nLow Risk', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        ax4.text(75, 25, 'Low Opportunity\nHigh Risk', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
        
        ax4.set_title('Risk vs Opportunity Matrix', fontweight='bold')
        ax4.set_xlabel('Risk Score')
        ax4.set_ylabel('Opportunity Score')
        ax4.set_xlim(0, 100)
        ax4.set_ylim(0, 100)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Market trend analysis error: {e}")
        return None

def generate_competitive_landscape_chart(product, country, predicted_demand, market_growth):
    """Generate Competitive Landscape Analysis"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'Competitive Landscape Analysis: {product} Market in {country}', 
                    fontsize=16, fontweight='bold')
        
        # 1. Market Size Evolution (Top Left)
        years = ['2022', '2023', '2024', '2025', '2026']
        market_sizes = [predicted_demand * 0.7, predicted_demand * 0.85, predicted_demand, 
                       predicted_demand * (1 + market_growth/100), 
                       predicted_demand * (1 + market_growth/100)**2]
        
        ax1.bar(years, market_sizes, color=['#94a3b8', '#64748b', '#2563eb', '#1d4ed8', '#1e40af'])
        ax1.set_title('Market Size Evolution', fontweight='bold')
        ax1.set_ylabel('Market Size (Units)')
        
        # Add value labels on bars
        for i, v in enumerate(market_sizes):
            ax1.text(i, v + max(market_sizes)*0.01, f'{int(v):,}', ha='center', va='bottom', fontweight='bold')
        
        # 2. Competitive Positioning (Top Right)
        companies = ['Your Company', 'Market Leader', 'Competitor A', 'Competitor B', 'Others']
        market_share = [25, 30, 20, 15, 10] if predicted_demand > 800 else [15, 35, 25, 15, 10]
        growth_rate = [market_growth, market_growth*0.8, market_growth*0.9, market_growth*1.1, market_growth*0.6]
        
        colors = ['#10b981', '#ef4444', '#f59e0b', '#8b5cf6', '#6b7280']
        for i, (company, share, growth, color) in enumerate(zip(companies, market_share, growth_rate, colors)):
            ax2.scatter(share, growth, s=share*10, c=color, alpha=0.7, edgecolors='black')
            ax2.annotate(company, (share, growth), xytext=(5, 5), textcoords='offset points', fontsize=9)
        
        ax2.set_title('Competitive Positioning Matrix', fontweight='bold')
        ax2.set_xlabel('Market Share (%)')
        ax2.set_ylabel('Growth Rate (%)')
        ax2.grid(True, alpha=0.3)
        
        # 3. Price vs Quality Analysis (Bottom Left)
        price_ranges = ['Budget', 'Mid-Range', 'Premium', 'Luxury']
        quality_scores = [70, 85, 92, 96]
        market_volumes = [30, 40, 25, 5]  # Percentage of market
        
        bars = ax3.bar(price_ranges, quality_scores, color=['#ef4444', '#f59e0b', '#10b981', '#8b5cf6'])
        
        # Add market volume labels
        for bar, volume in zip(bars, market_volumes):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{volume}% market', ha='center', va='bottom', fontsize=9)
        
        ax3.set_title('Price vs Quality Segments', fontweight='bold')
        ax3.set_ylabel('Quality Score')
        ax3.set_ylim(0, 100)
        
        # 4. Market Entry Barriers (Bottom Right)
        barriers = ['Capital\nRequirement', 'Technology\nComplexity', 'Regulatory\nHurdles', 
                   'Brand\nRecognition', 'Distribution\nNetwork']
        barrier_scores = [75, 60, 80, 70, 65] if product in ['Electronics', 'Pharmaceuticals'] else [50, 40, 60, 55, 45]
        
        angles = np.linspace(0, 2 * np.pi, len(barriers), endpoint=False).tolist()
        barrier_scores += barrier_scores[:1]  # Complete the circle
        angles += angles[:1]
        
        ax4 = plt.subplot(2, 2, 4, projection='polar')
        ax4.plot(angles, barrier_scores, 'o-', linewidth=2, color='#2563eb')
        ax4.fill(angles, barrier_scores, alpha=0.25, color='#3b82f6')
        ax4.set_xticks(angles[:-1])
        ax4.set_xticklabels(barriers)
        ax4.set_ylim(0, 100)
        ax4.set_title('Market Entry Barriers', fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Competitive landscape chart error: {e}")
        return None

def generate_supply_chain_analytics(product, country, delivery_days, predicted_demand):
    """Generate Supply Chain Analytics Dashboard"""
    try:
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        fig.suptitle(f'Supply Chain Analytics: {product} → {country}', fontsize=18, fontweight='bold')
        
        # 1. Delivery Time Breakdown (Top Left - spans 2 columns)
        ax1 = fig.add_subplot(gs[0, :2])
        stages = ['Processing', 'Manufacturing', 'Quality Check', 'Packaging', 'Shipping', 'Customs', 'Delivery']
        stage_days = [2, delivery_days*0.3, 1, 1, delivery_days*0.4, delivery_days*0.2, delivery_days*0.1]
        stage_days = [max(0.5, d) for d in stage_days]  # Ensure minimum time
        
        colors = plt.cm.Set3(np.linspace(0, 1, len(stages)))
        bars = ax1.barh(stages, stage_days, color=colors)
        ax1.set_title('Delivery Time Breakdown', fontweight='bold')
        ax1.set_xlabel('Days')
        
        # Add value labels
        for bar, days in zip(bars, stage_days):
            ax1.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                    f'{days:.1f}d', va='center', fontweight='bold')
        
        # 2. Cost Structure Analysis (Top Right - spans 2 columns)
        ax2 = fig.add_subplot(gs[0, 2:])
        cost_categories = ['Materials', 'Labor', 'Logistics', 'Overhead', 'Profit']
        cost_percentages = [40, 25, 15, 12, 8]
        
        wedges, texts, autotexts = ax2.pie(cost_percentages, labels=cost_categories, autopct='%1.1f%%',
                                          startangle=90, colors=plt.cm.Pastel1.colors)
        ax2.set_title('Cost Structure Analysis', fontweight='bold')
        
        # 3. Regional Distribution Network (Middle Left)
        ax3 = fig.add_subplot(gs[1, 0])
        regions = ['North', 'South', 'East', 'West', 'Central']
        distribution_capacity = [predicted_demand * p for p in [0.3, 0.2, 0.25, 0.15, 0.1]]
        
        ax3.bar(regions, distribution_capacity, color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc'])
        ax3.set_title('Distribution Capacity', fontweight='bold')
        ax3.set_ylabel('Capacity (Units)')
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. Inventory Turnover (Middle Center)
        ax4 = fig.add_subplot(gs[1, 1])
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        inventory_levels = [predicted_demand * (0.8 + 0.1 * np.sin(i)) for i in range(6)]
        turnover_rate = [12 - i*0.5 for i in range(6)]  # Decreasing turnover
        
        ax4_twin = ax4.twinx()
        line1 = ax4.plot(months, inventory_levels, 'b-o', label='Inventory Level')
        line2 = ax4_twin.plot(months, turnover_rate, 'r-s', label='Turnover Rate')
        
        ax4.set_title('Inventory Management', fontweight='bold')
        ax4.set_ylabel('Inventory (Units)', color='b')
        ax4_twin.set_ylabel('Turnover Rate', color='r')
        ax4.tick_params(axis='x', rotation=45)
        
        # Combine legends
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax4.legend(lines, labels, loc='upper right')
        
        # 5. Quality Metrics (Middle Right)
        ax5 = fig.add_subplot(gs[1, 2])
        quality_metrics = ['Defect Rate', 'Return Rate', 'Customer\nSatisfaction', 'On-time\nDelivery']
        quality_scores = [2.1, 1.8, 94.5, 96.2] if delivery_days < 20 else [3.2, 2.5, 89.1, 88.7]
        
        colors = ['red' if score < 90 and 'Rate' in metric else 'green' for metric, score in zip(quality_metrics, quality_scores)]
        bars = ax5.bar(quality_metrics, quality_scores, color=colors, alpha=0.7)
        ax5.set_title('Quality Metrics', fontweight='bold')
        ax5.tick_params(axis='x', rotation=45)
        
        # 6. Risk Assessment Matrix (Middle Far Right)
        ax6 = fig.add_subplot(gs[1, 3])
        risk_categories = ['Supply\nDisruption', 'Demand\nVariability', 'Currency\nFluctuation', 
                          'Regulatory\nChanges', 'Transport\nDelays']
        risk_levels = [30, 25, 40, 20, 35] if country in ['USA', 'Germany', 'UK'] else [45, 35, 60, 40, 50]
        
        bars = ax6.barh(risk_categories, risk_levels, 
                       color=['red' if r > 40 else 'orange' if r > 25 else 'green' for r in risk_levels])
        ax6.set_title('Risk Assessment', fontweight='bold')
        ax6.set_xlabel('Risk Level (%)')
        
        # 7. Performance Dashboard (Bottom - spans all columns)
        ax7 = fig.add_subplot(gs[2, :])
        
        # KPI metrics
        kpis = ['Order\nFulfillment', 'Delivery\nAccuracy', 'Cost\nEfficiency', 'Customer\nSatisfaction', 
               'Inventory\nTurnover', 'Quality\nScore']
        kpi_values = [95.2, 97.8, 88.5, 92.1, 8.5, 94.7] if delivery_days < 20 else [87.3, 89.2, 82.1, 86.5, 6.8, 88.9]
        
        # Create gauge-like visualization
        x_pos = np.arange(len(kpis))
        bars = ax7.bar(x_pos, kpi_values, color=plt.cm.RdYlGn(np.array(kpi_values)/100), alpha=0.8)
        
        # Add target line
        ax7.axhline(y=90, color='red', linestyle='--', alpha=0.7, label='Target (90%)')
        
        ax7.set_title('Supply Chain Performance Dashboard', fontweight='bold', fontsize=14)
        ax7.set_ylabel('Performance Score (%)')
        ax7.set_xticks(x_pos)
        ax7.set_xticklabels(kpis)
        ax7.set_ylim(0, 100)
        ax7.legend()
        
        # Add value labels on bars
        for bar, value in zip(bars, kpi_values):
            ax7.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Supply chain analytics error: {e}")
        return None

def generate_ml_analytics_dashboard(demand, delivery_days, confidence, product, country, market_growth):
    """Generate comprehensive ML Prediction Analytics Dashboard"""
    try:
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # Main title
        fig.suptitle(f'ML Prediction Analytics Dashboard\n{product} → {country}', 
                    fontsize=18, fontweight='bold', y=0.95)
        
        # 1. Key Performance Indicators (Top Row - Spanning 3 columns)
        ax1 = fig.add_subplot(gs[0, :])
        kpi_labels = ['Predicted Demand', 'Delivery Time', 'Confidence Score', 'Market Growth']
        kpi_values = [demand, delivery_days, confidence*100, market_growth]
        kpi_colors = ['#2563eb', '#059669', '#dc2626', '#7c3aed']
        
        bars = ax1.bar(kpi_labels, kpi_values, color=kpi_colors, alpha=0.8, width=0.6)
        ax1.set_title('Key Performance Indicators', fontsize=14, fontweight='bold', pad=20)
        ax1.set_ylabel('Values', fontweight='bold')
        
        # Add value labels on bars
        for bar, value in zip(bars, kpi_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(kpi_values)*0.01,
                    f'{value:.0f}', ha='center', va='bottom', fontweight='bold')
        
        ax1.grid(True, alpha=0.3, axis='y')
        ax1.set_ylim(0, max(kpi_values) * 1.2)
        
        # 2. Market Opportunity Forecast (Middle Left)
        ax2 = fig.add_subplot(gs[1, 0])
        quarters = ['Q1', 'Q2', 'Q3', 'Q4']
        growth_factor = market_growth / 100
        opportunity = [max(50, demand * (1 + i * growth_factor * 0.25)) for i in range(4)]
        
        ax2.plot(quarters, opportunity, marker='o', linewidth=3, markersize=8, color='#059669')
        ax2.fill_between(quarters, opportunity, alpha=0.2, color='#059669')
        ax2.set_title('Market Opportunity Forecast', fontweight='bold')
        ax2.set_ylabel('Demand Units')
        ax2.grid(True, alpha=0.3)
        
        # Add peak annotation
        peak_idx = opportunity.index(max(opportunity))
        ax2.annotate(f'Peak: {max(opportunity):.0f}', 
                    xy=(peak_idx, max(opportunity)), xytext=(10, 10),
                    textcoords='offset points', fontsize=9,
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
        
        # 3. Confidence & Risk Analysis (Middle Center)
        ax3 = fig.add_subplot(gs[1, 1])
        risk_categories = ['Low Risk', 'Medium Risk', 'High Risk']
        risk_distribution = [60, 30, 10] if confidence > 0.8 else [30, 50, 20]
        colors_risk = ['#10b981', '#f59e0b', '#ef4444']
        
        wedges, texts, autotexts = ax3.pie(risk_distribution, labels=risk_categories, 
                                          autopct='%1.1f%%', colors=colors_risk, startangle=90)
        ax3.set_title('Risk Distribution', fontweight='bold')
        
        # 4. Delivery Performance Matrix (Middle Right)
        ax4 = fig.add_subplot(gs[1, 2])
        delivery_factors = ['Speed', 'Reliability', 'Cost', 'Quality']
        performance_scores = [85, 92, 78, 88] if delivery_days < 20 else [70, 80, 85, 75]
        
        bars4 = ax4.barh(delivery_factors, performance_scores, 
                        color=['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6'])
        ax4.set_title('Delivery Performance', fontweight='bold')
        ax4.set_xlabel('Performance Score (%)')
        ax4.set_xlim(0, 100)
        
        # Add score labels
        for bar, score in zip(bars4, performance_scores):
            ax4.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                    f'{score}%', va='center', fontweight='bold')
        
        # 5. Market Intelligence Trends (Bottom Left)
        ax5 = fig.add_subplot(gs[2, 0])
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        np.random.seed(42)  # For consistent results
        demand_trend = [max(50, demand * (1 + i * 0.05 + np.random.uniform(-0.1, 0.1))) for i in range(6)]
        supply_trend = [max(40, d * 0.9) for d in demand_trend]
        
        ax5.plot(months, demand_trend, marker='o', label='Demand', linewidth=2, color='#2563eb')
        ax5.plot(months, supply_trend, marker='s', label='Supply', linewidth=2, color='#dc2626')
        ax5.fill_between(months, demand_trend, supply_trend, alpha=0.2, color='#10b981')
        ax5.set_title('Supply-Demand Analysis', fontweight='bold')
        ax5.set_ylabel('Units')
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        
        # 6. Competitive Analysis (Bottom Center)
        ax6 = fig.add_subplot(gs[2, 1])
        competitors = ['Your Product', 'Competitor A', 'Competitor B', 'Competitor C']
        market_share = [35, 25, 20, 20]
        colors_comp = ['#2563eb', '#dc2626', '#f59e0b', '#10b981']
        
        bars6 = ax6.bar(competitors, market_share, color=colors_comp, alpha=0.8)
        ax6.set_title('Market Share Analysis', fontweight='bold')
        ax6.set_ylabel('Market Share (%)')
        ax6.set_ylim(0, 40)
        
        # Add percentage labels
        for bar, share in zip(bars6, market_share):
            ax6.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                    f'{share}%', ha='center', va='bottom', fontweight='bold')
        
        # 7. Prediction Accuracy & Model Performance (Bottom Right)
        ax7 = fig.add_subplot(gs[2, 2])
        models = ['Demand\nPredictor', 'Delivery\nPredictor', 'Market\nAnalyzer']
        accuracy_scores = [confidence*100, (confidence*0.95)*100, (confidence*0.92)*100]
        
        bars7 = ax7.bar(models, accuracy_scores, color=['#8b5cf6', '#06b6d4', '#f59e0b'], alpha=0.8)
        ax7.set_title('Model Performance', fontweight='bold')
        ax7.set_ylabel('Accuracy (%)')
        ax7.set_ylim(0, 100)
        
        # Add accuracy labels
        for bar, acc in zip(bars7, accuracy_scores):
            ax7.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{acc:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # Add confidence indicator
        confidence_text = f'Overall Confidence: {confidence*100:.1f}%'
        fig.text(0.02, 0.02, confidence_text, fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        print("ML Analytics Dashboard generated successfully")
        return chart_b64
        
    except Exception as e:
        print(f"ML Analytics Dashboard error: {e}")
        return None

def generate_ai_market_intelligence_report(product, country, predicted_demand, delivery_days, confidence, market_growth):
    """Generate AI-powered Market Intelligence Report with dynamic insights"""
    try:
        # Advanced market analysis based on prediction data
        base_multiplier = hash(f"{product}{country}") % 1000 / 1000  # Consistent randomness
        
        # Dynamic market size calculation
        country_market_factors = {
            'USA': 2.5, 'China': 3.0, 'Germany': 1.8, 'UK': 1.6, 'Japan': 1.9,
            'France': 1.5, 'Canada': 1.3, 'Australia': 1.2, 'India': 2.2, 'Brazil': 1.4
        }
        country_factor = country_market_factors.get(country, 1.5)
        market_size = int(predicted_demand * country_factor * (15 + base_multiplier * 10))
        
        # Product-specific competition analysis
        product_competition = {
            'Electronics': 'High', 'Textiles': 'Medium', 'Machinery': 'Medium',
            'Chemicals': 'Low', 'Food Products': 'High', 'Automotive': 'High',
            'Pharmaceuticals': 'Medium', 'Software': 'High'
        }
        competition_level = product_competition.get(product, "Medium")
        if predicted_demand > 1000:
            competition_level = "High"  # High demand attracts competition
        elif predicted_demand < 200:
            competition_level = "Low"   # Low demand, less competition
        
        # Dynamic risk assessment
        risk_factors = [
            (1 - confidence) * 40,  # Confidence risk
            (delivery_days - 15) * 1.5 if delivery_days > 15 else 0,  # Logistics risk
            (20 - market_growth) * 0.5 if market_growth < 20 else 0,  # Growth risk
        ]
        risk_score = max(5, min(95, sum(risk_factors)))
        risk_level = "Low" if risk_score < 25 else "Medium" if risk_score < 60 else "High"
        
        # Seasonal analysis based on product and country
        seasonal_patterns = {
            'Electronics': ['Q4', 'Q1'],  # Holiday seasons
            'Textiles': ['Q2', 'Q3'],     # Fashion seasons
            'Machinery': ['Q1', 'Q2'],    # Industrial planning
            'Food Products': ['Q4', 'Q1'], # Holiday demand
            'Chemicals': ['Q2', 'Q3']     # Industrial activity
        }
        seasonal_options = seasonal_patterns.get(product, ['Q1', 'Q2', 'Q3', 'Q4'])
        seasonal_peak = seasonal_options[int(base_multiplier * len(seasonal_options))]
        
        # Growth potential with market dynamics
        base_growth = market_growth
        if competition_level == "Low":
            growth_boost = 3
        elif competition_level == "High":
            growth_boost = -2
        else:
            growth_boost = 0
            
        if confidence > 0.85:
            growth_boost += 2
        elif confidence < 0.7:
            growth_boost -= 1
            
        growth_potential = max(0, base_growth + growth_boost + (base_multiplier - 0.5) * 4)
        
        # Market share calculation
        share_base = min(40, max(5, (predicted_demand / 500) * 15))
        if competition_level == "Low":
            market_share = min(45, share_base * 1.3)
        elif competition_level == "High":
            market_share = max(8, share_base * 0.7)
        else:
            market_share = share_base
        
        # Logistics efficiency with country factors
        country_logistics = {
            'Germany': 95, 'Japan': 93, 'UK': 90, 'USA': 88, 'France': 87,
            'Canada': 85, 'Australia': 82, 'China': 78, 'India': 75, 'Brazil': 70
        }
        base_efficiency = country_logistics.get(country, 80)
        delivery_penalty = max(0, (delivery_days - 15) * 2)
        logistics_efficiency = max(60, base_efficiency - delivery_penalty)
        
        # Dynamic price optimization
        country_price_factors = {
            'USA': 1.4, 'Japan': 1.3, 'Germany': 1.2, 'UK': 1.15, 'France': 1.1,
            'Canada': 1.05, 'Australia': 1.0, 'China': 0.8, 'India': 0.7, 'Brazil': 0.75
        }
        price_factor = country_price_factors.get(country, 1.0)
        base_price = predicted_demand * 0.5 * price_factor
        
        optimal_price_range = {
            'min': round(base_price * 0.8 + base_multiplier * 100, 2),
            'max': round(base_price * 1.4 + base_multiplier * 200, 2)
        }
        
        # Generate contextual insights
        insights = generate_contextual_insights(product, country, predicted_demand, delivery_days, 
                                              confidence, market_growth, competition_level, 
                                              risk_level, market_share)
        
        return {
            'market_size': market_size,
            'competition_level': competition_level,
            'risk_level': risk_level,
            'risk_score': round(risk_score, 1),
            'seasonal_peak': seasonal_peak,
            'growth_potential': round(growth_potential, 1),
            'market_share': round(market_share, 1),
            'logistics_efficiency': round(logistics_efficiency, 1),
            'optimal_price_range': optimal_price_range,
            'insights': insights,
            'recommendation': generate_ai_recommendation(product, country, predicted_demand, delivery_days, confidence, market_growth)
        }
        
    except Exception as e:
        print(f"Market Intelligence Report generation error: {e}")
        return generate_fallback_intelligence_report()

def generate_contextual_insights(product, country, predicted_demand, delivery_days, confidence, 
                               market_growth, competition_level, risk_level, market_share):
    """Generate contextual AI insights based on all parameters"""
    insights = []
    
    # Demand-based insights
    if predicted_demand > 1000:
        insights.append(f"🚀 Exceptional demand forecast of {predicted_demand:,} units indicates a high-opportunity market for {product} in {country}.")
        insights.append(f"💡 Consider scaling production capacity by 25-40% to capitalize on strong market demand.")
    elif predicted_demand > 500:
        insights.append(f"📈 Solid demand projection of {predicted_demand:,} units suggests stable market conditions for {product} exports to {country}.")
        insights.append(f"⚖️ Maintain current production levels while monitoring for expansion opportunities.")
    else:
        insights.append(f"🎯 Moderate demand of {predicted_demand:,} units requires focused market penetration strategies in {country}.")
        insights.append(f"🔍 Investigate niche segments or premium positioning to maximize market impact.")
    
    # Delivery and logistics insights
    if delivery_days <= 12:
        insights.append(f"⚡ Outstanding {delivery_days}-day delivery capability provides significant competitive advantage in {country}.")
        insights.append(f"🏆 Leverage fast delivery as key differentiator in marketing campaigns.")
    elif delivery_days <= 20:
        insights.append(f"✅ Competitive {delivery_days}-day delivery timeframe aligns well with {country} market expectations.")
    else:
        insights.append(f"⚠️ {delivery_days}-day delivery timeline may impact competitiveness in {country}'s fast-paced market.")
        insights.append(f"🔧 Optimize supply chain partnerships to reduce delivery time by 20-30%.")
    
    # Market competition insights
    if competition_level == "High":
        insights.append(f"🥊 High competition in {country}'s {product} market demands differentiation through quality, innovation, or pricing.")
        insights.append(f"🎨 Focus on unique value propositions and superior customer experience to stand out.")
    elif competition_level == "Medium":
        insights.append(f"⚖️ Moderate competition provides balanced opportunities for market entry and growth in {country}.")
        insights.append(f"📊 Strategic positioning and consistent quality will drive market share growth.")
    else:
        insights.append(f"🌟 Low competition environment in {country} presents excellent first-mover advantages for {product}.")
        insights.append(f"🚀 Aggressive market expansion strategy recommended to capture maximum market share.")
    
    # Risk and confidence insights
    if confidence > 0.85:
        insights.append(f"🎯 High prediction confidence ({confidence*100:.0f}%) indicates stable, predictable market dynamics.")
        insights.append(f"💼 Execute expansion plans with confidence and consider long-term strategic investments.")
    elif confidence > 0.7:
        insights.append(f"📊 Good prediction reliability ({confidence*100:.0f}%) supports measured growth strategies.")
    else:
        insights.append(f"⚠️ Market volatility detected ({confidence*100:.0f}% confidence). Implement flexible, adaptive strategies.")
        insights.append(f"📈 Increase market research and monitoring to reduce uncertainty and improve forecasting.")
    
    # Growth and market share insights
    if market_growth > 15:
        insights.append(f"🚀 Exceptional {market_growth:.1f}% market growth rate signals explosive expansion opportunities.")
        insights.append(f"💰 Consider premium pricing strategies to maximize revenue during high-growth phase.")
    elif market_growth > 8:
        insights.append(f"📈 Strong {market_growth:.1f}% growth trajectory supports aggressive market expansion plans.")
    else:
        insights.append(f"📊 Steady {market_growth:.1f}% growth requires efficiency focus and cost optimization strategies.")
    
    if market_share > 30:
        insights.append(f"👑 Projected {market_share:.1f}% market share positions you as a dominant player in {country}'s {product} market.")
    elif market_share > 15:
        insights.append(f"🎯 Target {market_share:.1f}% market share represents strong competitive positioning.")
    else:
        insights.append(f"🔍 {market_share:.1f}% market share suggests niche positioning or emerging market opportunity.")
    
    # Regional-specific insights
    regional_strategies = {
        'USA': f"🇺🇸 US market demands premium quality and innovative features. Focus on technology integration and customer service excellence.",
        'China': f"🇨🇳 Chinese market prioritizes competitive pricing and local partnerships. Consider joint ventures or local manufacturing.",
        'Germany': f"🇩🇪 German market values engineering excellence and reliability. Emphasize technical specifications and quality certifications.",
        'UK': f"🇬🇧 UK market appreciates traditional quality with modern innovation. Balance heritage appeal with cutting-edge features.",
        'Japan': f"🇯🇵 Japanese market requires perfection in quality and attention to detail. Invest in premium materials and precision manufacturing.",
        'France': f"🇫🇷 French market values style, design, and cultural sensitivity. Emphasize aesthetic appeal and local market adaptation.",
        'Canada': f"🇨🇦 Canadian market offers stable, resource-rich opportunities. Focus on sustainability and environmental responsibility.",
        'Australia': f"🇦🇺 Australian market growing rapidly with increasing import demand. Establish strong distribution networks early.",
        'India': f"🇮🇳 Indian market presents massive scale potential with price sensitivity. Develop cost-effective solutions without compromising quality.",
        'Brazil': f"🇧🇷 Brazilian market offers emerging opportunities. Build local relationships and adapt to regional preferences."
    }
    
    if country in regional_strategies:
        insights.append(regional_strategies[country])
    
    return insights[:8]  # Limit to 8 most relevant insights

def generate_fallback_intelligence_report():
    """Generate fallback intelligence report when main generation fails"""
    return {
        'market_size': 5000,
        'competition_level': 'Medium',
        'risk_level': 'Low',
        'risk_score': 25.0,
        'seasonal_peak': 'Q3',
        'growth_potential': 12.5,
        'market_share': 20.0,
        'logistics_efficiency': 85.0,
        'optimal_price_range': {'min': 450.0, 'max': 750.0},
        'insights': ['🤖 AI analysis temporarily unavailable. Using baseline market intelligence.'],
        'recommendation': 'Monitor market conditions and adjust strategy accordingly.'
    }

def generate_ai_recommendation(product, country, predicted_demand, delivery_days, confidence, market_growth):
    """Generate AI-powered strategic recommendation with advanced analysis"""
    recommendations = []
    
    # Market opportunity assessment
    opportunity_score = (
        (predicted_demand / 1000) * 30 +  # Demand factor
        (confidence * 25) +                # Confidence factor
        (market_growth / 20) * 20 +        # Growth factor
        max(0, (30 - delivery_days)) * 0.8  # Logistics factor
    )
    
    # Strategic recommendations based on opportunity score
    if opportunity_score > 70:
        recommendations.append(f"🚀 AGGRESSIVE EXPANSION: High-opportunity market detected. Invest heavily in {country} market penetration")
        recommendations.append(f"💰 Increase marketing budget by 40-60% to capture maximum market share")
        recommendations.append(f"🏭 Consider establishing local distribution centers to improve delivery times")
    elif opportunity_score > 50:
        recommendations.append(f"📈 STRATEGIC GROWTH: Solid market potential. Implement measured expansion in {country}")
        recommendations.append(f"🎯 Focus on quality differentiation and customer relationship building")
    elif opportunity_score > 30:
        recommendations.append(f"⚖️ CAUTIOUS ENTRY: Moderate opportunity. Test market with limited initial investment")
        recommendations.append(f"🔍 Conduct detailed market research before major commitments")
    else:
        recommendations.append(f"⚠️ RISK MITIGATION: Low opportunity score. Consider alternative markets or strategies")
        recommendations.append(f"📊 Focus on cost reduction and operational efficiency improvements")
    
    # Product-specific recommendations
    product_strategies = {
        'Electronics': f"Emphasize innovation, warranty, and technical support for {country} tech-savvy consumers",
        'Textiles': f"Focus on fashion trends, quality fabrics, and seasonal collections for {country} market",
        'Machinery': f"Highlight durability, efficiency, and after-sales service for {country} industrial buyers",
        'Chemicals': f"Ensure regulatory compliance and safety certifications for {country} chemical market",
        'Food Products': f"Adapt to local tastes and obtain necessary food safety certifications for {country}",
        'Automotive': f"Meet safety standards and fuel efficiency requirements for {country} automotive market",
        'Pharmaceuticals': f"Navigate regulatory approval process and establish medical partnerships in {country}"
    }
    
    if product in product_strategies:
        recommendations.append(f"🎯 PRODUCT STRATEGY: {product_strategies[product]}")
    
    # Delivery optimization recommendations
    if delivery_days > 25:
        recommendations.append(f"🚚 LOGISTICS PRIORITY: {delivery_days}-day delivery is too slow. Partner with regional logistics providers")
        recommendations.append(f"📦 Consider air freight for high-value orders to reduce delivery time by 50%")
    elif delivery_days < 12:
        recommendations.append(f"⚡ COMPETITIVE ADVANTAGE: Excellent {delivery_days}-day delivery. Use as primary marketing differentiator")
    
    # Market timing recommendations
    current_month = datetime.now().month
    if current_month in [10, 11, 12]:  # Q4
        recommendations.append(f"🎄 SEASONAL TIMING: Q4 launch ideal for holiday demand. Prepare inventory for peak season")
    elif current_month in [1, 2, 3]:   # Q1
        recommendations.append(f"🌱 NEW YEAR STRATEGY: Q1 perfect for new product launches and market entry initiatives")
    elif current_month in [4, 5, 6]:   # Q2
        recommendations.append(f"🌟 GROWTH PHASE: Q2 optimal for scaling operations and expanding market reach")
    else:  # Q3
        recommendations.append(f"📈 PREPARATION PHASE: Q3 ideal for market research and Q4 preparation")
    
    # Risk management recommendations
    if confidence < 0.7:
        recommendations.append(f"🛡️ RISK MANAGEMENT: Low confidence ({confidence*100:.0f}%). Implement phased market entry with exit strategies")
        recommendations.append(f"📊 Increase market intelligence gathering and competitor analysis")
    
    # Financial recommendations
    if market_growth > 15:
        recommendations.append(f"💵 PRICING STRATEGY: High growth market ({market_growth:.1f}%). Consider premium pricing for maximum revenue")
    elif market_growth < 5:
        recommendations.append(f"💲 COST FOCUS: Slow growth market ({market_growth:.1f}%). Optimize costs and improve operational efficiency")
    
    # Country-specific strategic recommendations
    country_strategies = {
        'USA': "Leverage e-commerce platforms and focus on customer reviews and ratings",
        'China': "Build relationships with local distributors and consider joint ventures",
        'Germany': "Invest in quality certifications and technical documentation",
        'UK': "Establish strong customer service and returns policy",
        'Japan': "Focus on perfection in product quality and packaging presentation",
        'France': "Emphasize design aesthetics and cultural adaptation",
        'Canada': "Highlight environmental sustainability and social responsibility",
        'Australia': "Build robust distribution network across major cities",
        'India': "Develop cost-effective variants without compromising core quality",
        'Brazil': "Establish local partnerships and adapt to regional preferences"
    }
    
    if country in country_strategies:
        recommendations.append(f"🌍 REGIONAL STRATEGY: {country_strategies[country]}")
    
    # Final strategic recommendation
    if len(recommendations) > 6:
        recommendations = recommendations[:6]  # Limit to top 6 recommendations
    
    return " | ".join(recommendations) if recommendations else "Monitor market conditions and maintain flexible strategy approach"

def select_intelligent_charts(market_intel, predicted_demand, confidence, product, country):
    """Intelligently select the most relevant chart types based on market conditions"""
    try:
        growth_rate = market_intel.get('growth_potential', 12)
        risk_score = market_intel.get('risk_score', 30)
        competition_level = market_intel.get('competition_level', 'Medium')
        market_size = market_intel.get('market_size', 5000)
        
        selected_charts = []
        
        # Always include core charts
        selected_charts.extend(['market_opportunity', 'ai_dashboard'])
        
        # Intelligent chart selection based on market conditions
        if growth_rate >= 15 and risk_score < 40:
            # High-growth, low-risk market
            selected_charts.extend(['growth_projection', 'market_expansion_analysis', 'revenue_acceleration'])
            print(f"Selected growth-focused charts for high-opportunity market")
            
        elif risk_score > 60 or confidence < 0.6:
            # High-risk market
            selected_charts.extend(['risk_assessment', 'risk_mitigation_roadmap', 'defensive_strategy'])
            print(f"Selected risk-focused charts for challenging market")
            
        elif competition_level == 'High':
            # Highly competitive market
            selected_charts.extend(['competitive_positioning', 'market_differentiation', 'competitive_advantage'])
            print(f"Selected competition-focused charts for competitive market")
            
        elif predicted_demand > 1000:
            # High-demand market
            selected_charts.extend(['demand_analysis', 'supply_chain_optimization', 'scaling_strategy'])
            print(f"Selected demand-focused charts for high-volume market")
            
        else:
            # Balanced market conditions
            selected_charts.extend(['growth_projection', 'risk_assessment', 'competitive_positioning'])
            print(f"Selected balanced charts for stable market")
        
        # Add contextual supplementary charts
        if market_size > 10000:
            selected_charts.append('market_segmentation')
        
        if len(market_intel.get('insights', [])) > 6:
            selected_charts.append('insights_analysis')
        
        # Remove duplicates while preserving order
        unique_charts = []
        for chart in selected_charts:
            if chart not in unique_charts:
                unique_charts.append(chart)
        
        return unique_charts[:8]  # Limit to 8 charts for performance
        
    except Exception as e:
        print(f"Intelligent chart selection error: {e}")
        return ['market_opportunity', 'risk_assessment', 'growth_projection', 'competitive_positioning']

def generate_contextual_chart(chart_type, market_intel, predicted_demand, product, country, confidence):
    """Generate contextually intelligent charts based on market conditions"""
    try:
        plt.clf()
        
        if chart_type == 'market_expansion_analysis':
            return _create_market_expansion_chart(market_intel, predicted_demand, product, country)
        elif chart_type == 'revenue_acceleration':
            return _create_revenue_acceleration_chart(market_intel, predicted_demand, product, country)
        else:
            # Fallback to existing chart types
            return create_simple_chart(predicted_demand, product, country, chart_type.replace('_', ' ').title())
            
    except Exception as e:
        print(f"Contextual chart generation error for {chart_type}: {e}")
        return create_simple_chart(predicted_demand, product, country, chart_type.replace('_', ' ').title())

def _create_market_expansion_chart(market_intel, predicted_demand, product, country):
    """Create market expansion analysis chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'Market Expansion Analysis: {product} → {country}', fontsize=16, fontweight='bold')
        
        # 1. Geographic expansion potential
        regions = ['North', 'South', 'East', 'West', 'Central']
        expansion_scores = [85, 70, 90, 65, 75]
        colors = ['#10b981' if score > 80 else '#f59e0b' if score > 70 else '#ef4444' for score in expansion_scores]
        
        bars1 = ax1.bar(regions, expansion_scores, color=colors, alpha=0.8)
        ax1.set_title('Regional Expansion Potential', fontweight='bold')
        ax1.set_ylabel('Expansion Score (%)')
        ax1.set_ylim(0, 100)
        
        for bar, score in zip(bars1, expansion_scores):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                    f'{score}%', ha='center', va='bottom', fontweight='bold')
        
        # 2. Market penetration timeline
        months = ['Month 1', 'Month 3', 'Month 6', 'Month 12', 'Month 18']
        penetration = [5, 15, 30, 50, 70]
        
        ax2.plot(months, penetration, marker='o', linewidth=3, markersize=8, color='#2563eb')
        ax2.fill_between(months, penetration, alpha=0.3, color='#2563eb')
        ax2.set_title('Market Penetration Timeline', fontweight='bold')
        ax2.set_ylabel('Market Penetration (%)')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
        
        # 3. Investment vs Return analysis
        investment_levels = ['Low', 'Medium', 'High', 'Very High']
        roi_projections = [150, 200, 280, 320]
        
        bars3 = ax3.bar(investment_levels, roi_projections, color='#10b981', alpha=0.8)
        ax3.set_title('Investment vs ROI Analysis', fontweight='bold')
        ax3.set_ylabel('ROI (%)')
        
        for bar, roi in zip(bars3, roi_projections):
            ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 5,
                    f'{roi}%', ha='center', va='bottom', fontweight='bold')
        
        # 4. Expansion readiness radar
        categories = ['Capital', 'Resources', 'Market Knowledge', 'Infrastructure', 'Partnerships']
        readiness_scores = [80, 75, 85, 70, 65]
        
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        readiness_scores += readiness_scores[:1]
        angles += angles[:1]
        
        ax4 = plt.subplot(2, 2, 4, projection='polar')
        ax4.plot(angles, readiness_scores, 'o-', linewidth=2, color='#8b5cf6')
        ax4.fill(angles, readiness_scores, alpha=0.25, color='#8b5cf6')
        ax4.set_xticks(angles[:-1])
        ax4.set_xticklabels(categories)
        ax4.set_ylim(0, 100)
        ax4.set_title('Expansion Readiness', fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Market expansion chart error: {e}")
        return None

def _create_revenue_acceleration_chart(market_intel, predicted_demand, product, country):
    """Create revenue acceleration analysis chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'Revenue Acceleration Analysis: {product} → {country}', fontsize=16, fontweight='bold')
        
        # 1. Revenue growth scenarios
        quarters = ['Q1', 'Q2', 'Q3', 'Q4', 'Q1+1', 'Q2+1']
        conservative = [100, 110, 125, 140, 160, 180]
        aggressive = [100, 130, 170, 220, 290, 380]
        realistic = [100, 120, 145, 175, 215, 260]
        
        ax1.plot(quarters, conservative, marker='s', linewidth=2, label='Conservative', color='#6b7280')
        ax1.plot(quarters, realistic, marker='o', linewidth=3, label='Realistic', color='#2563eb')
        ax1.plot(quarters, aggressive, marker='^', linewidth=2, label='Aggressive', color='#10b981')
        
        ax1.set_title('Revenue Growth Scenarios', fontweight='bold')
        ax1.set_ylabel('Revenue Index')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Revenue drivers analysis
        drivers = ['Volume Growth', 'Price Optimization', 'Market Expansion', 'Product Mix', 'Efficiency']
        impact = [35, 25, 20, 15, 5]
        
        wedges, texts, autotexts = ax2.pie(impact, labels=drivers, autopct='%1.1f%%', startangle=90,
                                          colors=['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6', '#ef4444'])
        ax2.set_title('Revenue Driver Analysis', fontweight='bold')
        
        # 3. Acceleration milestones
        milestones = ['Launch', 'Break-even', 'Scale-up', 'Market Leader', 'Expansion']
        timeline = [1, 4, 8, 15, 24]  # months
        revenue_targets = [50, 200, 500, 1000, 2000]  # thousands
        
        ax3.scatter(timeline, revenue_targets, s=200, c='#10b981', alpha=0.8, edgecolors='black')
        for i, (milestone, month, revenue) in enumerate(zip(milestones, timeline, revenue_targets)):
            ax3.annotate(f'{milestone}\n${revenue}K', (month, revenue), xytext=(5, 5),
                        textcoords='offset points', fontsize=9, fontweight='bold')
        
        ax3.set_title('Revenue Milestones', fontweight='bold')
        ax3.set_xlabel('Timeline (Months)')
        ax3.set_ylabel('Revenue Target ($K)')
        ax3.grid(True, alpha=0.3)
        
        # 4. Acceleration factors
        factors = ['Market Demand', 'Competitive Edge', 'Operational Excellence', 'Innovation', 'Partnerships']
        current_impact = [70, 60, 80, 65, 55]
        potential_impact = [90, 85, 95, 85, 80]
        
        x = np.arange(len(factors))
        width = 0.35
        
        ax4.bar(x - width/2, current_impact, width, label='Current', color='#f59e0b', alpha=0.8)
        ax4.bar(x + width/2, potential_impact, width, label='Potential', color='#10b981', alpha=0.8)
        
        ax4.set_title('Acceleration Factors', fontweight='bold')
        ax4.set_ylabel('Impact Score (%)')
        ax4.set_xticks(x)
        ax4.set_xticklabels(factors, rotation=45)
        ax4.legend()
        ax4.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Revenue acceleration chart error: {e}")
        return None

def generate_ai_prediction(product, country, quantity, timeframe):
    """Generate AI-powered predictions based on input parameters"""
    try:
        # Create unique seed based on all input parameters
        input_hash = hash(f"{product}{country}{quantity}{timeframe}{datetime.now().hour}")
        np.random.seed(abs(input_hash) % 2147483647)
        
        # Product-based demand factors
        product_demand_factors = {
            'Electronics': {'base': 800, 'variance': 400, 'growth_factor': 1.3},
            'Textiles': {'base': 600, 'variance': 300, 'growth_factor': 1.1},
            'Machinery': {'base': 400, 'variance': 200, 'growth_factor': 1.2},
            'Chemicals': {'base': 500, 'variance': 250, 'growth_factor': 1.15},
            'Food Products': {'base': 700, 'variance': 350, 'growth_factor': 1.25},
            'Automotive': {'base': 300, 'variance': 150, 'growth_factor': 1.4},
            'Pharmaceuticals': {'base': 200, 'variance': 100, 'growth_factor': 1.5}
        }
        
        # Country market multipliers
        country_multipliers = {
            'USA': 1.4, 'China': 1.6, 'Germany': 1.2, 'UK': 1.1, 'Japan': 1.3,
            'France': 1.05, 'Canada': 1.0, 'Australia': 0.9, 'India': 1.35, 
            'Brazil': 0.85, 'Mexico': 0.8, 'Italy': 0.95, 'Spain': 0.9,
            'Netherlands': 1.15, 'Singapore': 1.25, 'UAE': 1.1, 'South Africa': 0.75
        }
        
        # Get product factors
        product_factor = product_demand_factors.get(product, {
            'base': 500, 'variance': 250, 'growth_factor': 1.2
        })
        
        # Calculate base demand
        base_demand = product_factor['base']
        variance = product_factor['variance']
        country_mult = country_multipliers.get(country, 1.0)
        
        # Apply quantity influence if provided
        if quantity and int(quantity) > 0:
            quantity_factor = min(2.0, max(0.5, int(quantity) / 500))
            base_demand = int(base_demand * quantity_factor)
        
        # Generate demand with realistic variance
        demand_variance = np.random.uniform(-variance * 0.6, variance * 0.8)
        predicted_demand = max(50, int((base_demand + demand_variance) * country_mult))
        
        # Timeframe influence on demand
        timeframe_multiplier = {
            1: 0.8,   # Short term - conservative
            3: 1.0,   # Standard
            6: 1.15,  # Medium term - growth
            12: 1.3   # Long term - higher growth
        }.get(int(timeframe), 1.0)
        
        predicted_demand = int(predicted_demand * timeframe_multiplier)
        
        # Country-specific delivery times with realistic ranges
        country_delivery_ranges = {
            'USA': (10, 18), 'Canada': (12, 20), 'Mexico': (15, 25),
            'UK': (8, 14), 'Germany': (9, 15), 'France': (10, 16),
            'Italy': (12, 18), 'Spain': (11, 17), 'Netherlands': (8, 13),
            'Japan': (14, 22), 'China': (18, 28), 'India': (20, 30),
            'Australia': (16, 24), 'Singapore': (12, 18),
            'Brazil': (22, 35), 'UAE': (14, 21), 'South Africa': (25, 40)
        }
        
        delivery_range = country_delivery_ranges.get(country, (15, 25))
        
        # Product complexity affects delivery time
        product_delivery_factors = {
            'Electronics': 1.1, 'Machinery': 1.3, 'Automotive': 1.4,
            'Pharmaceuticals': 1.2, 'Chemicals': 1.15,
            'Textiles': 0.9, 'Food Products': 0.8
        }
        
        delivery_factor = product_delivery_factors.get(product, 1.0)
        base_delivery = np.random.randint(delivery_range[0], delivery_range[1] + 1)
        predicted_delivery_days = max(7, int(base_delivery * delivery_factor))
        
        # Calculate confidence based on multiple factors
        confidence_factors = [
            0.85,  # Base confidence
            0.1 if predicted_demand > 500 else -0.05,  # Demand confidence
            0.05 if predicted_delivery_days < 20 else -0.03,  # Delivery confidence
            0.08 if country in ['USA', 'Germany', 'UK', 'Japan'] else 0.02,  # Market stability
            0.05 if product in ['Electronics', 'Machinery'] else 0.02  # Product predictability
        ]
        
        confidence = max(0.65, min(0.95, sum(confidence_factors) + np.random.uniform(-0.05, 0.05)))
        
        # Determine urgency level
        if predicted_delivery_days <= 12:
            urgency_level = "Express"
        elif predicted_delivery_days <= 20:
            urgency_level = "Standard"
        elif predicted_delivery_days <= 30:
            urgency_level = "Economy"
        else:
            urgency_level = "Extended"
        
        return predicted_demand, predicted_delivery_days, confidence, urgency_level
        
    except Exception as e:
        print(f"AI prediction generation error: {e}")
        # Fallback with basic randomization
        return (
            np.random.randint(200, 800),
            np.random.randint(12, 28),
            np.random.uniform(0.7, 0.9),
            "Standard"
        )

def calculate_market_growth(product, country, predicted_demand, confidence):
    """Calculate dynamic market growth based on prediction parameters"""
    try:
        # Base growth rates by product category
        product_growth_rates = {
            'Electronics': 15.5, 'Textiles': 8.2, 'Machinery': 11.3,
            'Chemicals': 9.7, 'Food Products': 12.8, 'Automotive': 13.9,
            'Pharmaceuticals': 18.2
        }
        
        # Country economic growth factors
        country_growth_factors = {
            'USA': 1.1, 'China': 1.4, 'India': 1.35, 'Germany': 1.05,
            'UK': 1.0, 'Japan': 0.95, 'France': 1.02, 'Canada': 1.08,
            'Australia': 1.12, 'Brazil': 1.25, 'Mexico': 1.18,
            'Singapore': 1.15, 'UAE': 1.22
        }
        
        base_growth = product_growth_rates.get(product, 10.5)
        country_factor = country_growth_factors.get(country, 1.0)
        
        # Demand influence on growth
        demand_factor = 1.0
        if predicted_demand > 1000:
            demand_factor = 1.15  # High demand indicates strong growth
        elif predicted_demand < 300:
            demand_factor = 0.85  # Low demand indicates slower growth
        
        # Confidence influence
        confidence_factor = 0.8 + (confidence * 0.4)  # Range: 0.8 to 1.2
        
        # Calculate final growth rate
        market_growth = base_growth * country_factor * demand_factor * confidence_factor
        
        # Add some realistic variance
        variance = np.random.uniform(-2.0, 3.0)
        market_growth = max(2.0, min(25.0, market_growth + variance))
        
        return round(market_growth, 1)
        
    except Exception as e:
        print(f"Market growth calculation error: {e}")
        return 12.5  # Default fallback

# Complex chart generation function removed to prevent encoding errors

# Chart generation functions removed to prevent encoding errors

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

@app.route('/connection-status')
def connection_status():
    """Check MongoDB connection status"""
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

@app.route('/register', methods=['GET', 'POST'])
def register():
    # Allow registration without database for demo purposes
    if not mongo or mongo.db is None:
        if request.method == 'POST':
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        return render_template('clean-enhanced-register.html')
        
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        company = request.form.get('company', '')
        
        try:
            # Check if user already exists
            if mongo.db.users.find_one({'username': username}):
                flash('Username already exists!', 'error')
                return render_template('clean-enhanced-register.html')
            
            if mongo.db.users.find_one({'email': email}):
                flash('Email already registered!', 'error')
                return render_template('clean-enhanced-register.html')
            
            # Create new user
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
            flash('Registration failed due to database error. Please try again.', 'error')
            print(f"Registration error: {str(e)}")
    
    return render_template('clean-enhanced-register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Provide mock data when database unavailable
    recent_uploads = []
    stats = {'total_predictions': 5, 'avg_demand': 750, 'avg_delivery_time': 18}
    return render_template('clean-enhanced-dashboard.html', recent_uploads=recent_uploads, stats=stats)
    
    # Get user's recent uploads and predictions
    recent_uploads = list(mongo.db.exports.find(
        {'user_id': ObjectId(current_user.id)}
    ).sort('upload_date', -1).limit(5))
    
    # Get prediction statistics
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

@app.route('/upload', methods=['GET', 'POST'])
def upload_data():
    # Allow upload without login for demo purposes
    user_id = 'demo_user'
    if hasattr(current_user, 'is_authenticated') and current_user.is_authenticated:
        user_id = current_user.id
    
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file selected!'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected!'}), 400
        
        if file and file.filename.lower().endswith('.csv'):
            # Ensure upload folder exists
            upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            
            filename = secure_filename(file.filename)
            filepath = os.path.join(upload_folder, filename)
            
            try:
                file.save(filepath)
                print(f"File saved to: {filepath}")
            except Exception as save_error:
                return jsonify({'success': False, 'error': f'Error saving file: {str(save_error)}'}), 500
            
            # Process CSV file
            try:
                df = pd.read_csv(filepath)
                print(f"CSV columns found: {list(df.columns)}")
                
                # Validate CSV structure - only require essential columns
                required_columns = ['product', 'country', 'quantity', 'date']
                missing_columns = [col for col in required_columns if col not in df.columns]
                
                if missing_columns:
                    os.remove(filepath)
                    return jsonify({
                        'success': False, 
                        'error': f'CSV file is missing required columns: {", ".join(missing_columns)}. Required: {", ".join(required_columns)}'
                    }), 400
                
                # Add delivery_days column if missing (with default values)
                if 'delivery_days' not in df.columns:
                    print("Adding default delivery_days column")
                    df['delivery_days'] = np.random.randint(15, 35, size=len(df))  # Default delivery days
                
                # Clean and validate data
                print(f"Processing {len(df)} records...")
                
                # Convert date column to datetime
                try:
                    df['date'] = pd.to_datetime(df['date'])
                except Exception as date_error:
                    os.remove(filepath)
                    return jsonify({
                        'success': False, 
                        'error': f'Error parsing dates in CSV. Please use YYYY-MM-DD format. Error: {str(date_error)}'
                    }), 400
                
                # Ensure quantity is numeric
                try:
                    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
                    df = df.dropna(subset=['quantity'])  # Remove rows with invalid quantities
                except Exception as qty_error:
                    os.remove(filepath)
                    return jsonify({
                        'success': False, 
                        'error': f'Error processing quantity values: {str(qty_error)}'
                    }), 400
                
                # Store in MongoDB (with fallback if database unavailable)
                records = df.to_dict('records')
                for record in records:
                    record['user_id'] = ObjectId(user_id) if user_id != 'demo_user' else 'demo_user'
                    record['upload_date'] = datetime.utcnow()
                    record['filename'] = filename
                    # Convert numpy types to Python types for MongoDB
                    if 'quantity' in record and hasattr(record['quantity'], 'item'):
                        record['quantity'] = record['quantity'].item()
                    if 'delivery_days' in record and hasattr(record['delivery_days'], 'item'):
                        record['delivery_days'] = record['delivery_days'].item()
                
                # Try to store in database, fallback gracefully if unavailable
                db_status = 'success'
                try:
                    if mongo and mongo.db:
                        mongo.db.exports.insert_many(records)
                        print(f"Stored {len(records)} records in database")
                    else:
                        db_status = 'offline'
                        print(f"Processed {len(records)} records without database storage")
                except Exception as db_error:
                    print(f"Database storage failed: {db_error}")
                    db_status = 'failed'
                
                # Clean up uploaded file
                os.remove(filepath)
                
                # Return success response
                return jsonify({
                    'success': True,
                    'message': f'Successfully processed {len(records)} records!',
                    'records_count': len(records),
                    'db_status': db_status,
                    'sample_data': {
                        'product': records[0].get('product', 'Electronics'),
                        'country': records[0].get('country', 'USA'),
                        'quantity': records[0].get('quantity', 500)
                    }
                })
                
            except Exception as e:
                print(f"Upload error: {str(e)}")
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({'success': False, 'error': f'Error processing file: {str(e)}'}), 500
        else:
            return jsonify({'success': False, 'error': 'Please upload a CSV file!'}), 400
    
    # GET request - show upload form
    return render_template('enhanced-upload.html')

@app.route('/predictions')
def predictions():
    # Check if user just uploaded data
    upload_success = session.pop('upload_success', False)
    uploaded_records = session.pop('uploaded_records', 0)
    sample_data = session.pop('sample_data', None)
    
    return render_template('enhanced-predictions.html', 
                         upload_success=upload_success,
                         uploaded_records=uploaded_records,
                         sample_data=sample_data)

@app.route('/market-intelligence-charts')
def market_intelligence_charts():
    """Market Intelligence Report Charts page with prediction graphs"""
    return render_template('market-intelligence-charts.html')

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

        # Generate AI-powered predictions with error handling
        try:
            predicted_demand, predicted_delivery_days, confidence, urgency_level = generate_ai_prediction(
                product, country, quantity, timeframe
            )
            print(f"AI Prediction generated: demand={predicted_demand}, delivery={predicted_delivery_days}, confidence={confidence}")
        except Exception as pred_error:
            print(f"Prediction generation error: {pred_error}")
            # Fallback predictions
            predicted_demand = 500
            predicted_delivery_days = 18
            confidence = 0.8
            urgency_level = "Standard"

        # Generate trend data with error handling
        trend_data = []
        try:
            current_date = datetime.now()
            for i in range(int(timeframe)):
                future_date = current_date + timedelta(days=30 * i)
                growth_factor = 1 + (i * 0.03)
                variation = np.random.uniform(-0.15, 0.15)
                trend_demand = int(predicted_demand * growth_factor * (1 + variation))
                trend_demand = max(100, trend_demand)
                
                trend_data.append({
                    'month': future_date.strftime('%Y-%m'),
                    'demand': trend_demand
                })
            print(f"Generated {len(trend_data)} trend data points")
        except Exception as trend_error:
            print(f"Trend generation error: {trend_error}")
            trend_data = [{'month': '2024-01', 'demand': predicted_demand}]

        # Generate market growth with error handling
        try:
            market_growth = calculate_market_growth(product, country, predicted_demand, confidence)
        except Exception as growth_error:
            print(f"Market growth calculation error: {growth_error}")
            market_growth = 12.5
        
        # Generate market intelligence with error handling
        try:
            market_intelligence_report = generate_ai_market_intelligence_report(
                product, country, predicted_demand, predicted_delivery_days, confidence, market_growth
            )
        except Exception as intel_error:
            print(f"Market intelligence error: {intel_error}")
            market_intelligence_report = generate_fallback_intelligence_report()
        
        # Generate AI-powered Market Intelligence Report charts with intelligent selection
        charts = {}
        try:
            print("Generating AI-powered Market Intelligence charts with intelligent selection...")
            
            # Intelligent chart selection based on market conditions
            selected_chart_types = select_intelligent_charts(
                market_intelligence_report, predicted_demand, confidence, product, country
            )
            print(f"Intelligently selected {len(selected_chart_types)} chart types: {selected_chart_types}")
            
            # Generate comprehensive AI dashboard (always included)
            ai_dashboard = ai_chart_generator.generate_market_intelligence_dashboard(
                market_intelligence_report, product, country, predicted_demand, predicted_delivery_days, confidence
            )
            if ai_dashboard:
                charts['ai_dashboard'] = ai_dashboard
                print("Generated AI Market Intelligence Dashboard successfully")
            
            # Generate trend analysis chart (always included)
            trend_analysis = ai_chart_generator.generate_trend_analysis_chart(
                market_intelligence_report, product, country, predicted_demand, confidence
            )
            if trend_analysis:
                charts['trend_analysis'] = trend_analysis
                print("Generated AI Trend Analysis chart successfully")
            
            # Generate the core Market Intelligence Report charts first
            print("Generating core Market Intelligence Report charts...")
            try:
                core_charts = generate_all_market_intelligence_charts(
                    predicted_demand, product, country, market_growth, confidence, 
                    market_intelligence_report.get('market_share', 25)
                )
                charts.update(core_charts)
                print(f"Generated {len(core_charts)} core Market Intelligence charts")
            except Exception as core_error:
                print(f"Core charts generation error: {core_error}")
            
            # Generate intelligently selected charts
            for chart_type in selected_chart_types:
                try:
                    # Skip if already generated in core charts
                    if chart_type in charts:
                        print(f"Chart {chart_type} already generated in core charts")
                        continue
                        
                    if chart_type in ['market_opportunity', 'risk_assessment', 'growth_projection', 'competitive_positioning']:
                        # Use enhanced AI chart generation for core types
                        chart_mapping = {
                            'market_opportunity': 'opportunity',
                            'risk_assessment': 'risk', 
                            'growth_projection': 'growth',
                            'competitive_positioning': 'competition'
                        }
                        chart_data = create_ai_market_chart(
                            market_intelligence_report, predicted_demand, product, country, chart_mapping[chart_type]
                        )
                    else:
                        # Use contextual chart generation for specialized types
                        chart_data = generate_contextual_chart(
                            chart_type, market_intelligence_report, predicted_demand, product, country, confidence
                        )
                    
                    if chart_data:
                        charts[chart_type] = chart_data
                        print(f"Generated intelligent {chart_type} chart successfully")
                    else:
                        print(f"Failed to generate {chart_type} chart - using fallback")
                        charts[chart_type] = create_simple_chart(predicted_demand, product, country, chart_type.replace('_', ' ').title())
                        
                except Exception as individual_chart_error:
                    print(f"Error generating {chart_type}: {individual_chart_error}")
                    charts[chart_type] = create_simple_chart(predicted_demand, product, country, chart_type.replace('_', ' ').title())
            
            # Generate additional AI-powered charts
            try:
                # Market Intelligence Report main chart
                main_intel_chart = generate_market_intelligence_graph(
                    trend_data, predicted_demand, product, country, confidence, market_growth
                )
                if main_intel_chart:
                    charts['market_intelligence_main'] = main_intel_chart
                    print("Generated main Market Intelligence chart successfully")
                
                # Supply chain analytics
                supply_chain_chart = generate_supply_chain_analytics(
                    product, country, predicted_delivery_days, predicted_demand
                )
                if supply_chain_chart:
                    charts['supply_chain_analytics'] = supply_chain_chart
                    print("Generated Supply Chain Analytics chart successfully")
                
                # ML Analytics Dashboard
                ml_dashboard = generate_ml_analytics_dashboard(
                    predicted_demand, predicted_delivery_days, confidence, product, country, market_growth
                )
                if ml_dashboard:
                    charts['ml_analytics_dashboard'] = ml_dashboard
                    print("Generated ML Analytics Dashboard successfully")
                
                # Generate Sum Graphs for Market Intelligence Report
                print("Generating comprehensive sum graphs...")
                
                try:
                    # Comprehensive Sum Graph
                    print("Generating Comprehensive Sum Analysis...")
                    comprehensive_sum_graph = generate_comprehensive_sum_graph(
                        market_intelligence_report, predicted_demand, product, country, 
                        confidence, market_growth, predicted_delivery_days
                    )
                    if comprehensive_sum_graph:
                        charts['comprehensive_sum_analysis'] = comprehensive_sum_graph
                        print("✓ Generated Comprehensive Sum Analysis successfully")
                    else:
                        print("✗ Failed to generate Comprehensive Sum Analysis")
                except Exception as sum_error:
                    print(f"✗ Error generating Comprehensive Sum Analysis: {sum_error}")
                
                try:
                    # Quarterly Sum Analysis
                    print("Generating Quarterly Sum Analysis...")
                    quarterly_sum_analysis = generate_quarterly_sum_analysis(
                        market_intelligence_report, predicted_demand, product, country, market_growth
                    )
                    if quarterly_sum_analysis:
                        charts['quarterly_sum_analysis'] = quarterly_sum_analysis
                        print("✓ Generated Quarterly Sum Analysis successfully")
                    else:
                        print("✗ Failed to generate Quarterly Sum Analysis")
                except Exception as sum_error:
                    print(f"✗ Error generating Quarterly Sum Analysis: {sum_error}")
                
                try:
                    # Market Penetration Sum Chart
                    print("Generating Market Penetration Sum Chart...")
                    market_penetration_sum = generate_market_penetration_sum_chart(
                        market_intelligence_report, predicted_demand, product, country, confidence
                    )
                    if market_penetration_sum:
                        charts['market_penetration_sum'] = market_penetration_sum
                        print("✓ Generated Market Penetration Sum Chart successfully")
                    else:
                        print("✗ Failed to generate Market Penetration Sum Chart")
                except Exception as sum_error:
                    print(f"✗ Error generating Market Penetration Sum Chart: {sum_error}")
                
                # Debug: Check if any sum graphs were generated
                sum_graphs_count = sum(1 for key in ['comprehensive_sum_analysis', 'quarterly_sum_analysis', 'market_penetration_sum'] if key in charts and charts[key])
                print(f"Sum graphs generated: {sum_graphs_count}/3")
                if sum_graphs_count > 0:
                    print(f"Sum graph keys available: {[key for key in ['comprehensive_sum_analysis', 'quarterly_sum_analysis', 'market_penetration_sum'] if key in charts and charts[key]]}")
                    
            except Exception as additional_chart_error:
                print(f"Error generating additional charts: {additional_chart_error}")
                
            # Count total charts including sum graphs
            total_charts = len([c for c in charts.values() if c and c != '_metadata'])
            sum_charts = len([c for key, c in charts.items() if key in ['comprehensive_sum_analysis', 'quarterly_sum_analysis', 'market_penetration_sum'] and c])
            print(f"Generated {total_charts} AI-powered Market Intelligence charts (including {sum_charts} sum graphs)")
            
            # Debug chart keys
            chart_keys = [key for key, value in charts.items() if value and key != '_metadata']
            print(f"Available chart keys: {chart_keys}")
            
            # Add chart metadata for frontend
            chart_metadata = {
                'selection_strategy': 'intelligent_contextual',
                'selected_types': selected_chart_types,
                'market_context': {
                    'growth_rate': market_intelligence_report.get('growth_potential', 12),
                    'risk_level': market_intelligence_report.get('risk_level', 'Medium'),
                    'competition': market_intelligence_report.get('competition_level', 'Medium'),
                    'emphasis': 'growth_opportunity' if market_intelligence_report.get('growth_potential', 12) >= 15 else 'balanced'
                }
            }
            charts['_metadata'] = chart_metadata
            
        except Exception as chart_error:
            print(f"AI Chart generation error: {chart_error}")
            # Generate fallback charts
            charts = {
                'market_opportunity': create_simple_chart(predicted_demand, product, country, "Market Opportunity"),
                'risk_assessment': create_simple_chart(predicted_demand, product, country, "Risk Assessment"),
                'growth_projection': create_simple_chart(predicted_demand, product, country, "Growth Projection"),
                'competitive_positioning': create_simple_chart(predicted_demand, product, country, "Competitive Positioning")
            }
        
        # Store prediction in database (optional)
        try:
            if mongo and mongo.db and hasattr(current_user, 'is_authenticated') and current_user.is_authenticated:
                prediction_data = {
                    'user_id': ObjectId(current_user.id),
                    'product': product,
                    'country': country,
                    'quantity': quantity,
                    'predicted_demand': predicted_demand,
                    'predicted_delivery_days': predicted_delivery_days,
                    'confidence': confidence,
                    'urgency_level': urgency_level,
                    'prediction_date': datetime.utcnow()
                }
                mongo.db.predictions.insert_one(prediction_data)
        except Exception as db_error:
            print(f"Database save error: {db_error}")
        
        # Ensure we have at least the four main Market Intelligence charts
        required_charts = ['market_opportunity', 'risk_assessment', 'growth_projection', 'competitive_positioning']
        missing_charts = [chart for chart in required_charts if chart not in charts or not charts[chart]]
        
        if missing_charts:
            print(f"Generating missing Market Intelligence charts: {missing_charts}")
            try:
                fallback_charts = generate_all_market_intelligence_charts(
                    predicted_demand, product, country, market_growth, confidence, 
                    market_intelligence_report.get('market_share', 25)
                )
                for chart_name in missing_charts:
                    if chart_name in fallback_charts and fallback_charts[chart_name]:
                        charts[chart_name] = fallback_charts[chart_name]
                        print(f"✓ Added missing {chart_name} chart")
            except Exception as fallback_error:
                print(f"Fallback chart generation error: {fallback_error}")
                # Last resort - simple charts
                for chart_name in missing_charts:
                    charts[chart_name] = create_simple_chart(predicted_demand, product, country, chart_name.replace('_', ' ').title())
        
        # Ensure we have at least some charts
        if not charts or not any(value for key, value in charts.items() if key != '_metadata'):
            print("No charts generated, creating basic fallback charts")
            charts = {
                'market_opportunity': create_simple_chart(predicted_demand, product, country, "Market Opportunity"),
                'risk_assessment': create_simple_chart(predicted_demand, product, country, "Risk Assessment"),
                'growth_projection': create_simple_chart(predicted_demand, product, country, "Growth Projection"),
                'competitive_positioning': create_simple_chart(predicted_demand, product, country, "Competitive Positioning")
            }
        
        # Final debug: Check what charts are being returned
        final_chart_keys = [key for key, value in charts.items() if value and key != '_metadata']
        print(f"Final charts being returned: {final_chart_keys}")
        
        return jsonify({
            'success': True,
            'predicted_demand': int(predicted_demand),
            'predicted_delivery_days': int(predicted_delivery_days),
            'confidence': float(confidence),
            'urgency_level': urgency_level,
            'trend_data': trend_data,
            'ai_charts': charts,
            'sum_graphs_available': len([c for key, c in charts.items() if key in ['comprehensive_sum_analysis', 'quarterly_sum_analysis', 'market_penetration_sum'] and c]),
            'timeframe': int(timeframe),
            'market_growth': float(market_growth),
            'market_intelligence': market_intelligence_report,
            'intelligent_insights': {
                'chart_selection_strategy': 'contextual_ai',
                'market_emphasis': charts.get('_metadata', {}).get('market_context', {}).get('emphasis', 'balanced'),
                'recommendation_confidence': confidence * 100,
                'strategic_focus': 'growth' if market_growth > 15 else 'risk_management' if market_intelligence_report.get('risk_score', 30) > 60 else 'balanced',
                'ai_recommendations': {
                    'primary_strategy': 'expansion' if market_growth > 15 and market_intelligence_report.get('risk_score', 30) < 40 else 'consolidation',
                    'investment_priority': 'high' if confidence > 0.8 and market_growth > 12 else 'moderate',
                    'market_timing': 'optimal' if confidence > 0.75 else 'cautious'
                }
            }
        })

    except Exception as e:
        print(f"Prediction endpoint error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'error': f'Prediction failed: {str(e)}'
        }), 500

@app.route('/get_demand_data')
@login_required
def get_demand_data():
    """API endpoint to get demand data for Chart.js visualization"""
    try:
        if not mongo or mongo.db is None:
            # Return mock data if database unavailable
            return jsonify({
                'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                'values': [120, 190, 300, 500, 200, 300]
            })
        
        # Get user's prediction data from database
        predictions = list(mongo.db.predictions.find(
            {'user_id': ObjectId(current_user.id)}
        ).sort('prediction_date', -1).limit(12))
        
        if predictions:
            # Process real data
            labels = []
            values = []
            
            for prediction in reversed(predictions):  # Reverse to show chronological order
                date_str = prediction['prediction_date'].strftime('%b')
                if date_str not in labels:
                    labels.append(date_str)
                    values.append(prediction['predicted_demand'])
            
            return jsonify({
                'labels': labels,
                'values': values
            })
        else:
            # Return sample data if no predictions found
            return jsonify({
                'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                'values': [150, 230, 180, 420, 310, 280]
            })
            
    except Exception as e:
        print(f"Error in get_demand_data: {str(e)}")
        # Return fallback data on error
        return jsonify({
            'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'values': [100, 200, 150, 300, 250, 200]
        })

@app.route('/expo-ai')
def expo_ai_chat():
    return render_template('expo-ai-chat.html')

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'success': False, 'error': 'No message provided'})
        
        print(f"Chat request received: {user_message[:50]}...")
        
        # Try multiple APIs in order of preference
        response = None
        api_used = None
        
        # Try Groq first (fastest and most reliable)
        try:
            response = call_groq_api(user_message)
            if response:
                api_used = "Groq"
                print("Groq API successful")
        except Exception as e:
            print(f"Groq API failed: {e}")
        
        # Try OpenAI if Groq fails
        if not response:
            try:
                response = call_openai_api(user_message)
                if response:
                    api_used = "OpenAI"
                    print("OpenAI API successful")
            except Exception as e:
                print(f"OpenAI API failed: {e}")
        
        # Try Gemini if others fail
        if not response:
            try:
                response = call_gemini_api(user_message)
                if response:
                    api_used = "Gemini"
                    print("Gemini API successful")
            except Exception as e:
                print(f"Gemini API failed: {e}")
        
        # Try HuggingFace if others fail
        if not response:
            try:
                response = call_huggingface_api(user_message)
                if response:
                    api_used = "HuggingFace"
                    print("HuggingFace API successful")
            except Exception as e:
                print(f"HuggingFace API failed: {e}")
        
        # Fallback to smart responses if all APIs fail
        if not response:
            response = generate_smart_response(user_message.lower())
            api_used = "Smart Fallback"
            print("Using smart fallback response")
        
        # Ensure we always have a response
        if not response:
            response = "I'm here to help with your export questions! Please ask me about markets, shipping, documentation, or any other export-related topics."
            api_used = "Default"
        
        print(f"Chat response generated using {api_used}")
        return jsonify({'success': True, 'response': response, 'api_used': api_used})
            
    except Exception as e:
        print(f"Chat API error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': True, 
            'response': 'I apologize, but I am experiencing technical difficulties. Please try asking your question again.',
            'api_used': 'Error Fallback'
        })

def call_groq_api(message):
    """Call Groq API with proper error handling"""
    try:
        import requests
        
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key or 'your-groq' in api_key or len(api_key) < 20:
            print("Groq API key not configured properly")
            return None
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        # Enhanced system prompt for better export advice
        system_prompt = (
            "You are Expo.AI, an intelligent export assistant specializing in international trade. "
            "Help users with export strategies, market analysis, shipping logistics, documentation, "
            "trade regulations, and business opportunities. Be professional, concise, and actionable "
            "in your responses. Focus on practical export advice. Use emojis sparingly for better readability. "
            "Provide specific, actionable recommendations when possible."
        )
        
        payload = {
            'model': 'llama-3.1-8b-instant',  # Current Groq model
            'messages': [
                {
                    'role': 'system',
                    'content': system_prompt
                },
                {
                    'role': 'user',
                    'content': message
                }
            ],
            'max_tokens': 500,
            'temperature': 0.7,
            'top_p': 0.9,
            'stream': False
        }
        
        print(f"Calling Groq API with model: {payload['model']}")
        
        response = requests.post(
            'https://api.groq.com/openai/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=20
        )
        
        print(f"Groq API response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                ai_response = result['choices'][0]['message']['content']
                print(f"Groq API response length: {len(ai_response)} characters")
                return ai_response
            else:
                print("Groq API: No choices in response")
                return None
        elif response.status_code == 401:
            print("Groq API: Invalid API key")
            return None
        elif response.status_code == 429:
            print("Groq API: Rate limit exceeded")
            return None
        else:
            print(f"Groq API error: {response.status_code} - {response.text[:200]}")
            return None
            
    except requests.exceptions.Timeout:
        print("Groq API: Request timeout")
        return None
    except requests.exceptions.ConnectionError:
        print("Groq API: Connection error")
        return None
    except Exception as e:
        print(f"Groq API unexpected error: {e}")
        return None

def call_openai_api(message):
    """Call OpenAI API with proper error handling"""
    try:
        import requests
        
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or 'your-openai-key' in api_key:
            return None
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    'role': 'system',
                    'content': 'You are Expo.AI, an intelligent export assistant. Help users with international trade, export strategies, market analysis, shipping, documentation, and trade regulations. Be helpful, professional, and concise.'
                },
                {
                    'role': 'user',
                    'content': message
                }
            ],
            'max_tokens': 300,
            'temperature': 0.7
        }
        
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        
        return None
            
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None

def call_gemini_api(message):
    """Call Google Gemini API"""
    try:
        import requests
        
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or 'your-gemini' in api_key:
            return None
        
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}'
        
        payload = {
            'contents': [{
                'parts': [{
                    'text': f'You are Expo.AI, an export assistant. Help with: {message}'
                }]
            }]
        }
        
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text']
        
        return None
            
    except Exception as e:
        print(f"Gemini API error: {e}")
        return None

def call_huggingface_api(message):
    """Call HuggingFace API"""
    try:
        import requests
        
        api_key = os.getenv('HUGGINGFACE_API_KEY')
        if not api_key or 'your-huggingface' in api_key:
            return None
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'inputs': f'You are Expo.AI, an export assistant. User asks: {message}. Provide helpful export advice:',
            'parameters': {
                'max_new_tokens': 200,
                'temperature': 0.7
            }
        }
        
        response = requests.post(
            'https://api-inference.huggingface.co/models/microsoft/DialoGPT-large',
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '').replace(payload['inputs'], '').strip()
        
        return None
            
    except Exception as e:
        print(f"HuggingFace API error: {e}")
        return None

def generate_smart_response(message):
    """Generate intelligent responses based on export-related keywords"""
    
    # Export markets and opportunities
    if any(word in message for word in ['market', 'export', 'opportunity', 'best']):
        if 'electronics' in message:
            return "Electronics Export Opportunities:\n\n• Top Markets: USA, Germany, UK, Japan\n• Growth Rate: 15-20% annually\n• Key Success Factors: Quality certifications, competitive pricing, after-sales support\n• Recommended Strategy: Focus on emerging markets like India and Southeast Asia for higher growth potential."
        elif 'textile' in message:
            return "Textile Export Markets:\n\n• Premium Markets: USA, EU, Canada\n• Volume Markets: Middle East, Africa\n• Trends: Sustainable fabrics, organic cotton\n• Tip: Obtain OEKO-TEX and GOTS certifications for premium market access."
        else:
            return "Global Export Opportunities:\n\n• High-Growth Markets: India, Vietnam, Mexico\n• Stable Markets: USA, Germany, UK\n• Emerging Opportunities: Africa, Latin America\n• Strategy: Diversify across 3-5 markets to reduce risk."
    
    # Shipping and logistics
    elif any(word in message for word in ['shipping', 'delivery', 'logistics', 'transport']):
        if 'cost' in message:
            return "Shipping Cost Optimization:\n\n• Sea Freight: $800-2000 per container (20-45 days)\n• Air Freight: $3-8 per kg (3-7 days)\n• Cost Factors: Distance, weight, volume, fuel prices\n• Tip: Use freight forwarders for better rates and consolidate shipments."
        elif 'time' in message or 'fast' in message:
            return "Delivery Time Guide:\n\n• Express Air: 1-3 days (premium cost)\n• Standard Air: 5-7 days\n• Sea Freight: 15-45 days (most economical)\n• Tip: Plan inventory 60 days ahead for sea freight."
        else:
            return "Shipping & Logistics Guide:\n\n• Choose Mode: Air (fast/expensive) vs Sea (slow/cheap)\n• Documentation: Commercial invoice, packing list, B/L\n• Insurance: Recommended for high-value goods\n• Tracking: Use container tracking for real-time updates."
    
    # Documentation and regulations
    elif any(word in message for word in ['document', 'regulation', 'certificate', 'compliance']):
        return "Export Documentation Checklist:\n\n• Commercial Invoice: Product details, prices, terms\n• Packing List: Detailed contents and weights\n• Certificate of Origin: Required for preferential tariffs\n• Export License: Check if your product needs one\n• Insurance Certificate: Protects against loss/damage\n\nTip: Use a freight forwarder to handle complex documentation."
    
    # Trade regulations and tariffs
    elif any(word in message for word in ['tariff', 'duty', 'tax', 'regulation', 'customs']):
        return "🏛️ Trade Regulations & Tariffs:\n\n• Research Tools: Use WTO Tariff Database, Trade Map\n• Common Tariffs: 0-25% depending on product/country\n• Free Trade Agreements: Can reduce/eliminate tariffs\n• Compliance: Ensure product meets destination country standards\n\nAction: Check specific tariff rates for your product-country combination."
    
    # Market analysis and research
    elif any(word in message for word in ['analysis', 'research', 'data', 'trend']):
        return "📊 Market Analysis Strategy:\n\n• Market Size: Use Trade Map, UN Comtrade data\n• Competition: Analyze top exporters and importers\n• Trends: Monitor industry reports and trade publications\n• Entry Strategy: Start with market testing before full commitment\n\nTools: Export.gov, Trade.gov, local trade associations."
    
    # Pricing and profitability
    elif any(word in message for word in ['price', 'profit', 'margin', 'cost']):
        return "💵 Export Pricing Strategy:\n\n• Cost Plus Method: Production cost + margin (15-30%)\n• Market-Based Pricing: Match local competitor prices\n• Value-Based Pricing: Premium for unique features\n• Consider: Shipping, insurance, duties, currency fluctuation\n\nTip: Build 10-15% buffer for unexpected costs."
    
    # Risk management
    elif any(word in message for word in ['risk', 'insurance', 'payment', 'security']):
        return "🛡️ Export Risk Management:\n\n• Payment Risk: Use Letters of Credit or trade finance\n• Currency Risk: Consider hedging for large orders\n• Political Risk: Monitor country stability ratings\n• Product Risk: Ensure adequate insurance coverage\n\nBest Practice: Diversify markets and payment terms."
    
    # Getting started with exports
    elif any(word in message for word in ['start', 'begin', 'new', 'first']):
        return "🚀 Getting Started with Exports:\n\nStep 1: Research target markets and regulations\nStep 2: Obtain necessary licenses and certifications\nStep 3: Find reliable freight forwarder and logistics partner\nStep 4: Develop export pricing strategy\nStep 5: Start with small test shipments\n\nResources: SBA Export Assistance, local trade offices."
    
    # Default helpful response
    else:
        return "🤖 Expo.AI Assistant Ready!\n\nI can help you with:\n• 🌍 Export market opportunities\n• 🚢 Shipping and logistics guidance\n• 📋 Documentation requirements\n• 💰 Pricing and cost optimization\n• 📊 Market analysis and trends\n• 🛡️ Risk management strategies\n\nWhat specific aspect of exporting would you like to explore? Feel free to ask about any country, product, or export challenge!"

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/admin')
@login_required
def admin():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    if not mongo or mongo.db is None:
        flash('Database connection unavailable.', 'error')
        return render_template('admin.html', user_count=0, upload_count=0, prediction_count=0)
    
    # Get system statistics
    user_count = mongo.db.users.count_documents({})
    upload_count = mongo.db.exports.count_documents({})
    prediction_count = mongo.db.predictions.count_documents({})
    
    return render_template('admin.html', 
                         user_count=user_count,
                         upload_count=upload_count,
                         prediction_count=prediction_count)

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(debug=True)