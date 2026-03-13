"""Test script to debug trend prediction display issue"""
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.demand_predictor import DemandPredictor

# Test 1: Check if model trains
print("=" * 60)
print("TEST 1: Model Training and Trend Prediction")
print("=" * 60)

try:
    model = DemandPredictor()
    
    # Generate test data
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery']
    countries = ['USA', 'UK', 'Germany']
    
    data = []
    for _ in range(500):
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))
        quantity = np.random.randint(50, 5000)
        
        data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity
        })
    
    df = pd.DataFrame(data)
    
    # Train model
    print("\nTraining model...")
    metrics = model.train(df)
    print(f"✓ Model trained successfully")
    print(f"  MAE: {metrics['mae']:.2f}")
    print(f"  R² Score: {metrics['r2_score']:.3f}")
    
    # Test 2: Single prediction
    print("\n" + "=" * 60)
    print("TEST 2: Single Prediction")
    print("=" * 60)
    
    pred = model.predict('Electronics', 'USA')
    print(f"✓ Prediction generated: {pred['predicted_demand']} units")
    print(f"  Confidence: {pred['confidence']:.1%}")
    
    # Test 3: Trend prediction
    print("\n" + "=" * 60)
    print("TEST 3: Trend Prediction")
    print("=" * 60)
    
    trend = model.predict_trend('Electronics', 'USA', months_ahead=6)
    print(f"✓ Trend predictions generated for 6 months:")
    for item in trend:
        print(f"  {item['month']}: {item['predicted_demand']} units")
    
    # Test 4: Check if trend data can be formatted for JavaScript
    print("\n" + "=" * 60)
    print("TEST 4: JavaScript Formatting")
    print("=" * 60)
    
    trend_data = [{'month': pred['month'], 'demand': pred['predicted_demand']} for pred in trend]
    print("✓ Trend data formatted for API response:")
    import json
    print(json.dumps(trend_data, indent=2))
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED - TREND DATA IS WORKING")
    print("=" * 60)
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()