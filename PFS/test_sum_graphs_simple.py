#!/usr/bin/env python3
"""
Simple test for sum graph generation
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from sum_graph_generator import generate_comprehensive_sum_graph, generate_quarterly_sum_analysis, generate_market_penetration_sum_chart

def test_sum_graphs():
    """Test sum graph generation with sample data"""
    
    # Sample market intelligence data
    market_intel = {
        'market_size': 5000,
        'competition_level': 'Medium',
        'risk_level': 'Low',
        'risk_score': 25.0,
        'seasonal_peak': 'Q3',
        'growth_potential': 12.5,
        'market_share': 20.0,
        'logistics_efficiency': 85.0,
        'optimal_price_range': {'min': 150.0, 'max': 250.0}
    }
    
    # Test parameters
    predicted_demand = 1000
    product = "Electronics"
    country = "USA"
    confidence = 0.85
    market_growth = 12.5
    delivery_days = 15
    
    print("Testing sum graph generation...")
    
    # Test 1: Comprehensive Sum Graph
    print("\n1. Testing Comprehensive Sum Graph...")
    try:
        result1 = generate_comprehensive_sum_graph(
            market_intel, predicted_demand, product, country, 
            confidence, market_growth, delivery_days
        )
        if result1:
            print("[SUCCESS] Comprehensive Sum Graph generated successfully")
            print(f"  Data length: {len(result1)} characters")
        else:
            print("[FAILED] Comprehensive Sum Graph generation failed")
    except Exception as e:
        print(f"[ERROR] Comprehensive Sum Graph error: {e}")
    
    # Test 2: Quarterly Sum Analysis
    print("\n2. Testing Quarterly Sum Analysis...")
    try:
        result2 = generate_quarterly_sum_analysis(
            market_intel, predicted_demand, product, country, market_growth
        )
        if result2:
            print("[SUCCESS] Quarterly Sum Analysis generated successfully")
            print(f"  Data length: {len(result2)} characters")
        else:
            print("[FAILED] Quarterly Sum Analysis generation failed")
    except Exception as e:
        print(f"[ERROR] Quarterly Sum Analysis error: {e}")
    
    # Test 3: Market Penetration Sum Chart
    print("\n3. Testing Market Penetration Sum Chart...")
    try:
        result3 = generate_market_penetration_sum_chart(
            market_intel, predicted_demand, product, country, confidence
        )
        if result3:
            print("[SUCCESS] Market Penetration Sum Chart generated successfully")
            print(f"  Data length: {len(result3)} characters")
        else:
            print("[FAILED] Market Penetration Sum Chart generation failed")
    except Exception as e:
        print(f"[ERROR] Market Penetration Sum Chart error: {e}")
    
    print("\nSum graph testing completed!")

if __name__ == "__main__":
    test_sum_graphs()