import sys
import traceback
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

print("=" * 60)
print("ML MODULE DIAGNOSTIC TEST")
print("=" * 60)

try:
    print("\n1. Testing DemandPredictor import...")
    from models.demand_predictor import DemandPredictor
    print("   ✓ DemandPredictor imported successfully")
except Exception as e:
    print(f"   ✗ DemandPredictor import FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n2. Testing DeliveryTimePredictor import...")
    from models.delivery_predictor import DeliveryTimePredictor
    print("   ✓ DeliveryTimePredictor imported successfully")
except Exception as e:
    print(f"   ✗ DeliveryTimePredictor import FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n3. Testing DemandPredictor initialization...")
    demand_model = DemandPredictor()
    print("   ✓ DemandPredictor initialized")
except Exception as e:
    print(f"   ✗ DemandPredictor initialization FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n4. Testing DeliveryTimePredictor initialization...")
    delivery_model = DeliveryTimePredictor()
    print("   ✓ DeliveryTimePredictor initialized")
except Exception as e:
    print(f"   ✗ DeliveryTimePredictor initialization FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n5. Generating sample training data...")
    np.random.seed(42)
    products = ['Electronics', 'Textiles', 'Machinery']
    countries = ['USA', 'UK', 'Germany']
    
    data = []
    for _ in range(100):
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
    
    df = pd.DataFrame(data)
    print(f"   ✓ Generated {len(df)} training samples")
except Exception as e:
    print(f"   ✗ Training data generation FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n6. Testing DemandPredictor.train()...")
    metrics = demand_model.train(df)
    print(f"   ✓ DemandPredictor trained successfully")
    print(f"      - MAE: {metrics['mae']:.2f}")
    print(f"      - R² Score: {metrics['r2_score']:.3f}")
except Exception as e:
    print(f"   ✗ DemandPredictor training FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n7. Testing DeliveryTimePredictor.train()...")
    metrics = delivery_model.train(df)
    print(f"   ✓ DeliveryTimePredictor trained successfully")
    print(f"      - MAE: {metrics['mae']:.2f} days")
    print(f"      - R² Score: {metrics['r2_score']:.3f}")
except Exception as e:
    print(f"   ✗ DeliveryTimePredictor training FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n8. Testing DemandPredictor.predict()...")
    result = demand_model.predict('Electronics', 'USA')
    print(f"   ✓ Prediction successful")
    print(f"      - Predicted Demand: {result['predicted_demand']} units")
    print(f"      - Confidence: {result['confidence']:.1%}")
except Exception as e:
    print(f"   ✗ DemandPredictor.predict() FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n9. Testing DeliveryTimePredictor.predict()...")
    result = delivery_model.predict('Electronics', 'USA', 500)
    print(f"   ✓ Prediction successful")
    print(f"      - Predicted Delivery Days: {result['predicted_delivery_days']}")
    print(f"      - Urgency: {result['urgency_level']}")
    print(f"      - Confidence: {result['confidence']:.1%}")
except Exception as e:
    print(f"   ✗ DeliveryTimePredictor.predict() FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

try:
    print("\n10. Testing DemandPredictor.predict_trend()...")
    trend = demand_model.predict_trend('Electronics', 'USA', 6)
    print(f"   ✓ Trend prediction successful")
    print(f"      - Generated {len(trend)} months of trend data")
except Exception as e:
    print(f"   ✗ DemandPredictor.predict_trend() FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("ALL ML MODULE TESTS PASSED ✓")
print("=" * 60)