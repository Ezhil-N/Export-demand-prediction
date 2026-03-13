"""
ML Model Test with API Response Format Verification
Tests that the ML models produce the correct format for the JavaScript frontend
"""

import json
import sys
import os
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from models.demand_predictor import DemandPredictor
from models.delivery_predictor import DeliveryTimePredictor
import pandas as pd
import numpy as np

def generate_test_data():
    """Generate test training data"""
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

def test_ml_models():
    """Test ML models"""
    print("\n" + "="*80)
    print("TESTING ML MODELS")
    print("="*80)
    
    print("\n1. Generating training data...")
    df = generate_test_data()
    print(f"   ✓ Generated {len(df)} samples")
    
    print("\n2. Training Demand Predictor...")
    demand_model = DemandPredictor()
    demand_model.train(df)
    print(f"   ✓ Model trained")
    
    print("\n3. Testing Demand Prediction...")
    prediction = demand_model.predict('Electronics', 'USA')
    print(f"   ✓ Prediction: {prediction['predicted_demand']} units")
    
    print("\n4. Testing Demand Trend Prediction (6 months)...")
    trend = demand_model.predict_trend('Electronics', 'USA', months_ahead=6)
    print(f"   ✓ Generated {len(trend)} trend predictions")
    
    print("\n5. Validating trend data format...")
    for i, item in enumerate(trend):
        print(f"   Item {i}: {item}")
        if 'month' not in item or 'predicted_demand' not in item:
            print(f"   ✗ Invalid format!")
            return False
    
    print(f"   ✓ All trend items have correct format")
    
    return True

def test_api_response_format():
    """Test the API response format"""
    print("\n" + "="*80)
    print("TESTING API RESPONSE FORMAT")
    print("="*80)
    
    print("\n1. Generating training data...")
    df = generate_test_data()
    print(f"   ✓ Generated {len(df)} samples")
    
    print("\n2. Training models...")
    demand_model = DemandPredictor()
    delivery_model = DeliveryTimePredictor()
    demand_model.train(df)
    delivery_model.train(df)
    print(f"   ✓ Models trained")
    
    print("\n3. Generating predictions...")
    product = 'Electronics'
    country = 'USA'
    quantity = 1000
    timeframe = 6
    
    # Get predictions from models
    demand_result = demand_model.predict(product, country)
    delivery_result = delivery_model.predict(product, country, quantity)
    
    predicted_demand = demand_result['predicted_demand']
    predicted_delivery_days = delivery_result['predicted_delivery_days']
    confidence = (demand_result['confidence'] + delivery_result['confidence']) / 2
    urgency_level = delivery_result['urgency_level']
    
    print(f"   ✓ Predictions generated:")
    print(f"     - Demand: {predicted_demand}")
    print(f"     - Delivery: {predicted_delivery_days} days")
    print(f"     - Confidence: {confidence:.2f}")
    print(f"     - Urgency: {urgency_level}")
    
    # Get trend data
    print("\n4. Getting trend predictions...")
    trend_predictions = demand_model.predict_trend(product, country, int(timeframe))
    
    # Convert to API format
    trend_data = [{'month': pred['month'], 'demand': pred['predicted_demand']} 
                  for pred in trend_predictions]
    
    print(f"   ✓ Generated {len(trend_data)} trend points")
    
    # Build API response (same format as in app.py)
    api_response = {
        'success': True,
        'predicted_demand': predicted_demand,
        'predicted_delivery_days': predicted_delivery_days,
        'confidence': confidence,
        'urgency_level': urgency_level,
        'trend_data': trend_data,
        'timeframe': int(timeframe),
        'market_growth': np.random.uniform(5, 20)
    }
    
    print("\n5. Validating API response structure...")
    
    required_fields = [
        'success',
        'predicted_demand', 
        'predicted_delivery_days',
        'confidence',
        'urgency_level',
        'trend_data',
        'timeframe',
        'market_growth'
    ]
    
    for field in required_fields:
        if field not in api_response:
            print(f"   ✗ Missing field: {field}")
            return False
        print(f"   ✓ {field}: {api_response[field]}")
    
    print("\n6. Validating trend_data...")
    trend_data = api_response['trend_data']
    
    if not isinstance(trend_data, list):
        print(f"   ✗ trend_data is not a list: {type(trend_data)}")
        return False
    
    print(f"   ✓ trend_data is a list with {len(trend_data)} items")
    
    if len(trend_data) != api_response['timeframe']:
        print(f"   ✗ Mismatch: {len(trend_data)} items vs {api_response['timeframe']} timeframe")
        return False
    
    print(f"   ✓ Trend data count matches timeframe")
    
    print("\n7. Validating each trend item...")
    for i, item in enumerate(trend_data):
        print(f"\n   Item {i}:")
        
        # Check required fields
        if 'month' not in item:
            print(f"      ✗ Missing 'month' field")
            return False
        
        if 'demand' not in item:
            print(f"      ✗ Missing 'demand' field")
            return False
        
        print(f"      ✓ month: {item['month']}")
        print(f"      ✓ demand: {item['demand']}")
        
        # Validate month format (YYYY-MM)
        month_str = item['month']
        if not isinstance(month_str, str):
            print(f"      ✗ Month is not string: {type(month_str)}")
            return False
        
        if len(month_str) != 7 or month_str[4] != '-':
            print(f"      ✗ Invalid month format: {month_str} (expected YYYY-MM)")
            return False
        
        print(f"      ✓ Month format: YYYY-MM")
        
        # Validate demand
        if not isinstance(item['demand'], (int, float)):
            print(f"      ✗ Demand not numeric: {type(item['demand'])}")
            return False
        
        if item['demand'] <= 0:
            print(f"      ⚠ Warning: Non-positive demand: {item['demand']}")
        else:
            print(f"      ✓ Demand is positive")
    
    print("\n8. Testing JSON serialization...")
    try:
        json_str = json.dumps(api_response)
        print(f"   ✓ Serializable: {len(json_str)} bytes")
        
        parsed = json.loads(json_str)
        print(f"   ✓ Deserializable")
    except Exception as e:
        print(f"   ✗ JSON error: {str(e)}")
        return False
    
    return True

def test_javascript_parsing():
    """Test that JavaScript can parse the response"""
    print("\n" + "="*80)
    print("TESTING JAVASCRIPT PARSING COMPATIBILITY")
    print("="*80)
    
    # Generate test response
    df = generate_test_data()
    
    demand_model = DemandPredictor()
    demand_model.train(df)
    trend_predictions = demand_model.predict_trend('Electronics', 'USA', months_ahead=3)
    trend_data = [{'month': pred['month'], 'demand': pred['predicted_demand']} 
                  for pred in trend_predictions]
    
    api_response = {
        'success': True,
        'predicted_demand': 2500,
        'predicted_delivery_days': 20,
        'confidence': 0.85,
        'urgency_level': 'Standard',
        'trend_data': trend_data,
        'timeframe': 3,
        'market_growth': 12.5
    }
    
    print("\n1. Simulating JavaScript fetch and JSON parsing...")
    json_str = json.dumps(api_response)
    result = json.loads(json_str)  # Simulates JavaScript JSON.parse()
    
    print(f"   ✓ Parsed: {type(result)}")
    
    # Simulate the parseYearMonth function
    print("\n2. Simulating parseYearMonth() function...")
    
    def parseYearMonth(yearMonthStr):
        """Simulate the JavaScript parseYearMonth function"""
        try:
            if not yearMonthStr or not isinstance(yearMonthStr, str):
                print(f"      ✗ Invalid input: {yearMonthStr}")
                return 'N/A'
            
            parts = yearMonthStr.split('-')
            if len(parts) != 2:
                print(f"      ✗ Cannot split: {yearMonthStr}")
                return yearMonthStr
            
            year, month = parts
            year_num = int(year)
            month_num = int(month)
            
            if month_num < 1 or month_num > 12:
                print(f"      ✗ Invalid month: {month}")
                return yearMonthStr
            
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            month_label = month_names[month_num - 1] + " '" + str(year_num)[-2:]
            
            return month_label
        except Exception as e:
            print(f"      ✗ Error: {str(e)}")
            return yearMonthStr
    
    # Test parseYearMonth on trend data
    print("\n   Testing date parsing for each trend item:")
    for item in result['trend_data']:
        monthLabel = parseYearMonth(item['month'])
        print(f"   ✓ '{item['month']}' → '{monthLabel}'")
    
    # Simulate chart data creation
    print("\n3. Simulating chart data creation...")
    months = []
    forecastData = []
    
    for item in result['trend_data']:
        monthLabel = parseYearMonth(item['month'])
        months.append(monthLabel)
        demandNum = int(item['demand'])
        forecastData.append(demandNum)
    
    print(f"   ✓ Chart months: {months}")
    print(f"   ✓ Chart data: {forecastData}")
    
    if len(months) == len(forecastData) and len(months) > 0:
        print(f"   ✓ Data arrays ready for Chart.js")
    else:
        print(f"   ✗ Data array mismatch!")
        return False
    
    return True

if __name__ == '__main__':
    print("\n╔" + "="*78 + "╗")
    print("║" + " "*15 + "ML MODEL TEST WITH API RESPONSE VERIFICATION" + " "*19 + "║")
    print("╚" + "="*78 + "╝")
    
    try:
        # Run all tests
        tests = [
            ("ML Models", test_ml_models),
            ("API Response Format", test_api_response_format),
            ("JavaScript Compatibility", test_javascript_parsing)
        ]
        
        failed = False
        for test_name, test_func in tests:
            if not test_func():
                print(f"\n✗ {test_name} FAILED")
                failed = True
            else:
                print(f"\n✓ {test_name} PASSED")
        
        if not failed:
            print("\n" + "="*80)
            print("✓ ALL TESTS PASSED - READY FOR FRONTEND")
            print("="*80 + "\n")
        else:
            print("\n" + "="*80)
            print("✗ SOME TESTS FAILED")
            print("="*80 + "\n")
            sys.exit(1)
        
    except Exception as e:
        print(f"\n✗ Test error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)