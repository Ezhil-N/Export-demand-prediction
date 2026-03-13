#!/usr/bin/env python3
"""
Model Fix Script - Retrain and save models with proper versioning
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime, timedelta
from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor

def generate_training_data():
    """Generate consistent training data"""
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']

    data = []
    for _ in range(2000):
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

def retrain_and_save_models():
    """Retrain models and save with joblib"""
    print("=== Model Retraining Script ===")
    
    # Generate training data
    print("Generating training data...")
    df = generate_training_data()
    print(f"Generated {len(df)} training samples")
    
    # Ensure models directory exists
    os.makedirs('models', exist_ok=True)
    
    # Train demand model
    print("\n1. Training Demand Model...")
    demand_model = DemandPredictor()
    demand_metrics = demand_model.train(df)
    
    # Save demand model with joblib
    demand_path = 'models/demand_model.pkl'
    demand_model.save_model(demand_path)
    print(f"Demand model saved to {demand_path}")
    
    # Train delivery model
    print("\n2. Training Delivery Model...")
    delivery_model = DeliveryTimePredictor()
    delivery_metrics = delivery_model.train(df)
    
    # Save delivery model with joblib
    delivery_path = 'models/delivery_model.pkl'
    delivery_model.save_model(delivery_path)
    print(f"Delivery model saved to {delivery_path}")
    
    # Test loading
    print("\n3. Testing Model Loading...")
    test_demand = DemandPredictor()
    if test_demand.load_model(demand_path):
        print("✓ Demand model loads successfully")
    else:
        print("✗ Demand model loading failed")
    
    test_delivery = DeliveryTimePredictor()
    if test_delivery.load_model(delivery_path):
        print("✓ Delivery model loads successfully")
    else:
        print("✗ Delivery model loading failed")
    
    # Test predictions
    print("\n4. Testing Predictions...")
    try:
        demand_pred = test_demand.predict('Electronics', 'USA')
        print(f"✓ Demand prediction: {demand_pred['predicted_demand']}")
    except Exception as e:
        print(f"✗ Demand prediction failed: {e}")
    
    try:
        delivery_pred = test_delivery.predict('Electronics', 'USA', 1000)
        print(f"✓ Delivery prediction: {delivery_pred['predicted_delivery_days']} days")
    except Exception as e:
        print(f"✗ Delivery prediction failed: {e}")
    
    print("\n=== Model Retraining Complete ===")

if __name__ == "__main__":
    retrain_and_save_models()