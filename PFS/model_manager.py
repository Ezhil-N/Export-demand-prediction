#!/usr/bin/env python3
"""
Model Manager - Handles model loading, saving, and version compatibility
"""

import os
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor
import sklearn

class ModelManager:
    def __init__(self):
        self.demand_model = None
        self.delivery_model = None
        self.models_dir = "models"
        self.demand_model_path = os.path.join(self.models_dir, "demand_model.pkl")
        self.delivery_model_path = os.path.join(self.models_dir, "delivery_model.pkl")
        
        # Ensure models directory exists
        os.makedirs(self.models_dir, exist_ok=True)
        
    def retrain_and_save_models(self):
        """Retrain models with current scikit-learn version and save"""
        print("=== Model Retraining & Saving ===")
        print(f"Using scikit-learn version: {sklearn.__version__}")
        
        # Generate training data
        training_data = self._generate_training_data()
        print(f"Generated {len(training_data)} training samples")
        
        # Train demand model
        print("\n1. Training Demand Model...")
        self.demand_model = DemandPredictor()
        demand_metrics = self.demand_model.train(training_data)
        
        # Save demand model with joblib
        try:
            joblib.dump(self.demand_model, self.demand_model_path)
            print(f"   [OK] Demand model saved to {self.demand_model_path}")
        except Exception as e:
            print(f"   [ERROR] Failed to save demand model: {e}")
            return False
            
        # Train delivery model
        print("\n2. Training Delivery Model...")
        self.delivery_model = DeliveryTimePredictor()
        delivery_metrics = self.delivery_model.train(training_data)
        
        # Save delivery model with joblib
        try:
            joblib.dump(self.delivery_model, self.delivery_model_path)
            print(f"   [OK] Delivery model saved to {self.delivery_model_path}")
        except Exception as e:
            print(f"   [ERROR] Failed to save delivery model: {e}")
            return False
            
        print("\n=== Model Training Complete ===")
        print(f"Demand Model - R²: {demand_metrics['r2_score']:.3f}")
        print(f"Delivery Model - R²: {delivery_metrics['r2_score']:.3f}")
        
        return True
    
    def load_models(self):
        """Load models with proper error handling"""
        print("=== Loading Models ===")
        print(f"Current scikit-learn version: {sklearn.__version__}")
        
        demand_loaded = self._load_demand_model()
        delivery_loaded = self._load_delivery_model()
        
        if not demand_loaded or not delivery_loaded:
            print("Some models failed to load. Retraining...")
            return self.retrain_and_save_models()
            
        return True
    
    def _load_demand_model(self):
        """Load demand model with error handling"""
        if not os.path.exists(self.demand_model_path):
            print(f"[X] Demand model not found: {self.demand_model_path}")
            return False
            
        try:
            self.demand_model = joblib.load(self.demand_model_path)
            print(f"[OK] Demand model loaded from {self.demand_model_path}")
            
            # Verify model is trained
            if hasattr(self.demand_model, 'is_trained') and self.demand_model.is_trained:
                print(f"     Features: {len(self.demand_model.feature_columns)}")
                return True
            else:
                print("[X] Loaded demand model is not trained")
                return False
                
        except Exception as e:
            print(f"[ERROR] Failed to load demand model: {e}")
            print(f"         Error type: {type(e).__name__}")
            return False
    
    def _load_delivery_model(self):
        """Load delivery model with error handling"""
        if not os.path.exists(self.delivery_model_path):
            print(f"[X] Delivery model not found: {self.delivery_model_path}")
            return False
            
        try:
            self.delivery_model = joblib.load(self.delivery_model_path)
            print(f"[OK] Delivery model loaded from {self.delivery_model_path}")
            
            # Verify model is trained
            if hasattr(self.delivery_model, 'is_trained') and self.delivery_model.is_trained:
                print(f"     Features: {len(self.delivery_model.feature_columns)}")
                return True
            else:
                print("[X] Loaded delivery model is not trained")
                return False
                
        except Exception as e:
            print(f"[ERROR] Failed to load delivery model: {e}")
            print(f"         Error type: {type(e).__name__}")
            return False
    
    def predict_demand(self, product, country):
        """Make demand prediction with error handling"""
        if not self.demand_model or not self.demand_model.is_trained:
            print("[ERROR] Demand model not available")
            return self._fallback_demand_prediction(product, country)
            
        try:
            result = self.demand_model.predict(product, country)
            print(f"[OK] Demand prediction: {result['predicted_demand']} units")
            return result
        except Exception as e:
            print(f"[ERROR] Demand prediction failed: {e}")
            return self._fallback_demand_prediction(product, country)
    
    def predict_delivery(self, product, country, quantity=500):
        """Make delivery prediction with error handling"""
        if not self.delivery_model or not self.delivery_model.is_trained:
            print("[ERROR] Delivery model not available")
            return self._fallback_delivery_prediction(product, country, quantity)
            
        try:
            result = self.delivery_model.predict(product, country, quantity)
            print(f"[OK] Delivery prediction: {result['predicted_delivery_days']} days")
            return result
        except Exception as e:
            print(f"[ERROR] Delivery prediction failed: {e}")
            return self._fallback_delivery_prediction(product, country, quantity)
    
    def predict_trend(self, product, country, months=6):
        """Make trend prediction with error handling"""
        if not self.demand_model or not self.demand_model.is_trained:
            print("[ERROR] Demand model not available for trend prediction")
            return self._fallback_trend_prediction(months)
            
        try:
            result = self.demand_model.predict_trend(product, country, months)
            print(f"[OK] Trend prediction: {len(result)} months")
            return result
        except Exception as e:
            print(f"[ERROR] Trend prediction failed: {e}")
            return self._fallback_trend_prediction(months)
    
    def _fallback_demand_prediction(self, product, country):
        """Fallback demand prediction when model fails"""
        base_demand = np.random.randint(200, 2000)
        return {
            'predicted_demand': base_demand,
            'confidence': 0.65,
            'product': product,
            'country': country,
            'prediction_date': datetime.now().strftime('%Y-%m-%d')
        }
    
    def _fallback_delivery_prediction(self, product, country, quantity):
        """Fallback delivery prediction when model fails"""
        # Simple country-based delivery times
        country_days = {
            'USA': 18, 'Canada': 16, 'UK': 14, 'Germany': 15, 'France': 16,
            'Japan': 25, 'China': 30, 'Australia': 35, 'Brazil': 28
        }
        
        base_days = country_days.get(country, 20)
        delivery_days = base_days + np.random.randint(-3, 4)
        delivery_days = max(7, min(45, delivery_days))
        
        urgency = "Standard" if delivery_days <= 20 else "Economy"
        
        return {
            'predicted_delivery_days': delivery_days,
            'confidence': 0.70,
            'urgency_level': urgency,
            'product': product,
            'country': country,
            'quantity': quantity,
            'ship_date': datetime.now().strftime('%Y-%m-%d')
        }
    
    def _fallback_trend_prediction(self, months):
        """Fallback trend prediction when model fails"""
        predictions = []
        base_demand = 1000
        
        for i in range(months):
            future_date = datetime.now().replace(day=1) + pd.DateOffset(months=i)
            growth = 1 + (i * 0.03)  # 3% monthly growth
            variation = np.random.uniform(-0.1, 0.1)
            demand = int(base_demand * growth * (1 + variation))
            
            predictions.append({
                'month': future_date.strftime('%Y-%m'),
                'demand': max(100, demand)
            })
        
        return predictions
    
    def _generate_training_data(self):
        """Generate realistic training data"""
        np.random.seed(42)
        
        products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
        countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']
        
        data = []
        for _ in range(2000):
            product = np.random.choice(products)
            country = np.random.choice(countries)
            date = datetime(2020, 1, 1) + pd.Timedelta(days=np.random.randint(0, 1460))
            
            # Generate realistic quantity
            base_qty = {'Electronics': 800, 'Textiles': 1200, 'Machinery': 300, 
                       'Chemicals': 600, 'Food Products': 1500}[product]
            quantity = int(base_qty * np.random.uniform(0.5, 2.0))
            
            # Generate realistic delivery days
            base_days = {'USA': 18, 'UK': 14, 'Germany': 15, 'France': 16, 
                        'Canada': 16, 'Australia': 35, 'Japan': 25, 'China': 30}[country]
            delivery_days = int(base_days * np.random.uniform(0.7, 1.3))
            delivery_days = max(7, min(50, delivery_days))
            
            data.append({
                'product': product,
                'country': country,
                'date': date,
                'quantity': quantity,
                'delivery_days': delivery_days
            })
        
        return pd.DataFrame(data)
    
    def test_predictions(self):
        """Test model predictions"""
        print("\n=== Testing Model Predictions ===")
        
        test_cases = [
            ('Electronics', 'USA'),
            ('Textiles', 'Germany'),
            ('Machinery', 'Japan')
        ]
        
        for product, country in test_cases:
            print(f"\nTesting: {product} -> {country}")
            
            # Test demand prediction
            demand_result = self.predict_demand(product, country)
            print(f"  Demand: {demand_result['predicted_demand']} units (confidence: {demand_result['confidence']:.1%})")
            
            # Test delivery prediction
            delivery_result = self.predict_delivery(product, country, 1000)
            print(f"  Delivery: {delivery_result['predicted_delivery_days']} days ({delivery_result['urgency_level']})")
            
            # Test trend prediction
            trend_result = self.predict_trend(product, country, 3)
            print(f"  Trend: {len(trend_result)} months forecasted")

def main():
    """Main function to retrain and test models"""
    manager = ModelManager()
    
    # Option 1: Retrain models (recommended for version compatibility)
    print("Choose an option:")
    print("1. Retrain models (recommended)")
    print("2. Load existing models")
    print("3. Test existing models")
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        success = manager.retrain_and_save_models()
        if success:
            manager.test_predictions()
    elif choice == "2":
        success = manager.load_models()
        if success:
            manager.test_predictions()
    elif choice == "3":
        manager.load_models()
        manager.test_predictions()
    else:
        print("Invalid choice. Retraining models...")
        manager.retrain_and_save_models()
        manager.test_predictions()

if __name__ == "__main__":
    main()