"""
ML Module Debug Test - Diagnose the trend chart issue
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor

def test_demand_predictor():
    """Test the demand predictor"""
    print("\n" + "="*80)
    print("TESTING DEMAND PREDICTOR")
    print("="*80)
    
    # Create sample training data
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']
    
    sample_data = []
    for _ in range(2000):
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))
        quantity = np.random.randint(50, 5000)
        delivery_days = np.random.randint(7, 45)
        
        sample_data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity,
            'delivery_days': delivery_days
        })
    
    df = pd.DataFrame(sample_data)
    
    # Initialize and train
    print("\n1. Initializing DemandPredictor...")
    predictor = DemandPredictor()
    
    print("2. Training model with sample data...")
    metrics = predictor.train(df)
    print(f"   - Training complete")
    print(f"   - MAE: {metrics['mae']:.2f}")
    print(f"   - RMSE: {metrics['rmse']:.2f}")
    print(f"   - R² Score: {metrics['r2_score']:.3f}")
    
    # Test single prediction
    print("\n3. Testing single prediction...")
    try:
        prediction = predictor.predict('Electronics', 'USA')
        print(f"   ✓ Prediction successful:")
        print(f"   - Predicted Demand: {prediction['predicted_demand']}")
        print(f"   - Confidence: {prediction['confidence']:.2f}")
        print(f"   - Full response: {prediction}")
    except Exception as e:
        print(f"   ✗ Prediction failed: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # Test trend prediction
    print("\n4. Testing trend prediction (6 months)...")
    try:
        trend = predictor.predict_trend('Electronics', 'USA', months_ahead=6)
        print(f"   ✓ Trend prediction successful:")
        print(f"   - Generated {len(trend)} predictions")
        for i, pred in enumerate(trend):
            print(f"   - [{i}] Month: {pred['month']}, Demand: {pred['predicted_demand']}")
        print(f"\n   Full trend response:")
        print(f"   {trend}")
    except Exception as e:
        print(f"   ✗ Trend prediction failed: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # Test different timeframes
    print("\n5. Testing trend predictions with different timeframes...")
    for months in [1, 3, 6, 12]:
        try:
            trend = predictor.predict_trend('Textiles', 'Germany', months_ahead=months)
            print(f"   ✓ {months} month(s): Generated {len(trend)} predictions")
        except Exception as e:
            print(f"   ✗ {months} month(s) failed: {str(e)}")
    
    return predictor

def test_delivery_predictor():
    """Test the delivery time predictor"""
    print("\n" + "="*80)
    print("TESTING DELIVERY TIME PREDICTOR")
    print("="*80)
    
    # Create sample training data
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery', 'Chemicals', 'Food Products']
    countries = ['USA', 'UK', 'Germany', 'France', 'Canada', 'Australia', 'Japan', 'China']
    
    sample_data = []
    for _ in range(2000):
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))
        quantity = np.random.randint(50, 5000)
        delivery_days = np.random.randint(7, 45)
        
        sample_data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity,
            'delivery_days': delivery_days
        })
    
    df = pd.DataFrame(sample_data)
    
    # Initialize and train
    print("\n1. Initializing DeliveryTimePredictor...")
    predictor = DeliveryTimePredictor()
    
    print("2. Training model with sample data...")
    metrics = predictor.train(df)
    print(f"   - Training complete")
    print(f"   - MAE: {metrics['mae']:.2f} days")
    print(f"   - RMSE: {metrics['rmse']:.2f} days")
    print(f"   - R² Score: {metrics['r2_score']:.3f}")
    
    # Test single prediction
    print("\n3. Testing single prediction...")
    try:
        prediction = predictor.predict('Electronics', 'USA', quantity=1000)
        print(f"   ✓ Prediction successful:")
        print(f"   - Predicted Delivery Days: {prediction['predicted_delivery_days']}")
        print(f"   - Urgency Level: {prediction['urgency_level']}")
        print(f"   - Confidence: {prediction['confidence']:.2f}")
        print(f"   - Full response: {prediction}")
    except Exception as e:
        print(f"   ✗ Prediction failed: {str(e)}")
        import traceback
        traceback.print_exc()

def test_api_response_format():
    """Test the API response format for trend charts"""
    print("\n" + "="*80)
    print("TESTING API RESPONSE FORMAT")
    print("="*80)
    
    # Initialize demand model
    predictor = DemandPredictor()
    
    # Create sample training data
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery']
    countries = ['USA', 'UK', 'Germany']
    
    sample_data = []
    for _ in range(500):
        product = np.random.choice(products)
        country = np.random.choice(countries)
        date = datetime(2020, 1, 1) + timedelta(days=np.random.randint(0, 1460))
        quantity = np.random.randint(50, 5000)
        
        sample_data.append({
            'product': product,
            'country': country,
            'date': date,
            'quantity': quantity,
        })
    
    df = pd.DataFrame(sample_data)
    predictor.train(df)
    
    # Get trend data
    print("\n1. Getting trend data from model...")
    trend_data = predictor.predict_trend('Electronics', 'USA', months_ahead=6)
    
    print("\n2. Trend data format check:")
    print(f"   - Type: {type(trend_data)}")
    print(f"   - Length: {len(trend_data)}")
    print(f"   - First item: {trend_data[0] if trend_data else 'EMPTY'}")
    
    print("\n3. Converting trend data for JavaScript...")
    converted_data = []
    for pred in trend_data:
        converted_data.append({
            'month': pred['month'],
            'demand': pred['predicted_demand']
        })
    
    print(f"   - Converted data sample: {converted_data[0] if converted_data else 'EMPTY'}")
    
    print("\n4. Simulating API JSON response...")
    import json
    api_response = {
        'success': True,
        'predicted_demand': 1500,
        'predicted_delivery_days': 20,
        'confidence': 0.85,
        'urgency_level': 'Standard',
        'trend_data': converted_data,
        'timeframe': 6,
        'market_growth': 12.5
    }
    
    json_str = json.dumps(api_response)
    print(f"   - JSON serializable: ✓")
    print(f"   - Response size: {len(json_str)} bytes")
    print(f"\n   - Sample JSON (first 500 chars):")
    print(f"   {json_str[:500]}...")

if __name__ == '__main__':
    try:
        print("\n╔" + "="*78 + "╗")
        print("║" + " "*20 + "ML MODULE DEBUG TEST" + " "*38 + "║")
        print("╚" + "="*78 + "╝")
        
        # Run tests
        demand_pred = test_demand_predictor()
        test_delivery_predictor()
        test_api_response_format()
        
        print("\n" + "="*80)
        print("ALL TESTS COMPLETED")
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()