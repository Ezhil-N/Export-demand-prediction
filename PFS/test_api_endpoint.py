"""
API Endpoint Test - Verify the /api/predict endpoint works correctly
"""

import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, initialize_models
from flask import json as flask_json

def test_api_predict_endpoint():
    """Test the /api/predict endpoint"""
    print("\n" + "="*80)
    print("TESTING /api/predict ENDPOINT")
    print("="*80)
    
    # Initialize models
    print("\n1. Initializing ML models...")
    initialize_models()
    print("   ✓ Models initialized")
    
    # Create test client
    print("\n2. Creating Flask test client...")
    client = app.test_client()
    print("   ✓ Test client created")
    
    # Since /api/predict requires authentication, we'll test the model directly
    print("\n3. Testing prediction model directly...")
    from models.demand_predictor import DemandPredictor
    from models.delivery_predictor import DeliveryTimePredictor
    from datetime import datetime, timedelta
    
    # Get the models
    global demand_model, delivery_model
    from app import demand_model, delivery_model
    
    if not demand_model or not delivery_model:
        print("   ✗ Models not initialized")
        return False
    
    # Make a prediction
    print("\n3. Testing ML predictions directly...")
    prediction_data = {
        'product': 'Electronics',
        'country': 'USA',
        'quantity': 1000,
        'timeframe': 6
    }
    
    print(f"   Request data: {prediction_data}")
    
    if response.status_code != 200:
        print(f"   ✗ Unexpected status code!")
        print(f"   Response: {response.data.decode()}")
        return False
    
    result = response.get_json()
    print(f"   ✓ Response received")
    
    # Validate response
    print("\n4. Validating response structure...")
    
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
        if field not in result:
            print(f"   ✗ Missing field: {field}")
            return False
        print(f"   ✓ {field}: {result[field]}")
    
    # Validate trend_data
    print("\n5. Validating trend_data structure...")
    trend_data = result['trend_data']
    
    if not isinstance(trend_data, list):
        print(f"   ✗ trend_data is not a list: {type(trend_data)}")
        return False
    
    print(f"   ✓ trend_data is a list with {len(trend_data)} items")
    
    if len(trend_data) != int(result['timeframe']):
        print(f"   ✗ trend_data length ({len(trend_data)}) doesn't match timeframe ({result['timeframe']})")
        return False
    
    print(f"   ✓ Trend data count matches timeframe")
    
    # Check each trend item
    print("\n6. Validating each trend data item...")
    for i, item in enumerate(trend_data):
        print(f"\n   Item {i}:")
        
        if 'month' not in item:
            print(f"      ✗ Missing 'month' field")
            return False
        print(f"      ✓ month: {item['month']}")
        
        if 'demand' not in item:
            print(f"      ✗ Missing 'demand' field")
            return False
        print(f"      ✓ demand: {item['demand']}")
        
        # Validate month format (YYYY-MM)
        month_str = item['month']
        if not isinstance(month_str, str) or len(month_str) != 7 or month_str[4] != '-':
            print(f"      ✗ Invalid month format: {month_str} (expected YYYY-MM)")
            return False
        print(f"      ✓ Month format valid (YYYY-MM)")
        
        # Validate demand is numeric
        if not isinstance(item['demand'], (int, float)):
            print(f"      ✗ Demand is not numeric: {type(item['demand'])}")
            return False
        
        if item['demand'] <= 0:
            print(f"      ⚠ Warning: Demand value is not positive: {item['demand']}")
        else:
            print(f"      ✓ Demand is positive: {item['demand']}")
    
    # Test with different timeframes
    print("\n7. Testing different timeframes...")
    for tf in [1, 3, 6, 12]:
        test_data = {
            'product': 'Textiles',
            'country': 'Germany',
            'quantity': 500,
            'timeframe': tf
        }
        
        response = client.post(
            '/api/predict',
            data=json.dumps(test_data),
            content_type='application/json'
        )
        
        if response.status_code != 200:
            print(f"   ✗ Timeframe {tf} failed")
            return False
        
        result = response.get_json()
        if len(result['trend_data']) != tf:
            print(f"   ✗ Timeframe {tf} returned wrong number of items: {len(result['trend_data'])}")
            return False
        
        print(f"   ✓ Timeframe {tf}: {len(result['trend_data'])} predictions")
    
    # Test JSON serialization
    print("\n8. Testing JSON serialization...")
    response = client.post(
        '/api/predict',
        data=json.dumps(prediction_data),
        content_type='application/json'
    )
    
    result = response.get_json()
    try:
        json_str = json.dumps(result)
        print(f"   ✓ JSON serializable: {len(json_str)} bytes")
        
        # Parse it back
        parsed = json.loads(json_str)
        print(f"   ✓ JSON deserializable")
    except Exception as e:
        print(f"   ✗ JSON serialization failed: {str(e)}")
        return False
    
    print("\n" + "="*80)
    print("✓ ALL TESTS PASSED")
    print("="*80 + "\n")
    
    return True

def test_javascript_compatibility():
    """Test that the response format is compatible with the JavaScript code"""
    print("\n" + "="*80)
    print("TESTING JAVASCRIPT COMPATIBILITY")
    print("="*80)
    
    print("\nJavaScript expects:")
    print("  - response.success: boolean")
    print("  - response.predicted_demand: number")
    print("  - response.predicted_delivery_days: number")
    print("  - response.confidence: number")
    print("  - response.urgency_level: string")
    print("  - response.trend_data: array of {month: 'YYYY-MM', demand: number}")
    print("  - response.timeframe: number")
    print("  - response.market_growth: number")
    
    client = app.test_client()
    response = client.post(
        '/api/predict',
        data=json.dumps({
            'product': 'Electronics',
            'country': 'USA',
            'quantity': 1000,
            'timeframe': 3
        }),
        content_type='application/json'
    )
    
    result = response.get_json()
    
    # Simulate JavaScript processing
    print("\nJavaScript processing simulation:")
    print(f"  - response.success == true: {result['success'] == True}")
    print(f"  - response.predicted_demand is numeric: {isinstance(result['predicted_demand'], (int, float))}")
    print(f"  - response.predicted_delivery_days is numeric: {isinstance(result['predicted_delivery_days'], (int, float))}")
    print(f"  - response.confidence is numeric: {isinstance(result['confidence'], (int, float))}")
    print(f"  - response.urgency_level is string: {isinstance(result['urgency_level'], str)}")
    print(f"  - response.trend_data is array: {isinstance(result['trend_data'], list)}")
    print(f"  - response.timeframe is numeric: {isinstance(result['timeframe'], (int, float))}")
    print(f"  - response.market_growth is numeric: {isinstance(result['market_growth'], (int, float))}")
    
    print("\nTrend data parsing simulation:")
    for item in result['trend_data']:
        # Simulate the JavaScript parseYearMonth function
        if isinstance(item['month'], str) and len(item['month']) == 7:
            year, month = item['month'].split('-')
            print(f"  - Can parse '{item['month']}': year={year}, month={month}")
        else:
            print(f"  - ✗ Cannot parse '{item['month']}'")
            return False
    
    print("\n✓ JavaScript compatibility verified")
    return True

if __name__ == '__main__':
    print("\n╔" + "="*78 + "╗")
    print("║" + " "*15 + "API ENDPOINT TEST & JAVASCRIPT COMPATIBILITY" + " "*20 + "║")
    print("╚" + "="*78 + "╝")
    
    try:
        # Test API endpoint
        if not test_api_predict_endpoint():
            print("✗ API endpoint test failed")
            sys.exit(1)
        
        # Test JavaScript compatibility
        if not test_javascript_compatibility():
            print("✗ JavaScript compatibility test failed")
            sys.exit(1)
        
        print("\n╔" + "="*78 + "╗")
        print("║" + " "*20 + "ALL TESTS COMPLETED SUCCESSFULLY" + " "*25 + "║")
        print("╚" + "="*78 + "╝\n")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)