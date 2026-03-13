#!/usr/bin/env python3
"""
Test script for sum graph generation
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from sum_graph_generator import (
    generate_comprehensive_sum_graph, 
    generate_quarterly_sum_analysis, 
    generate_market_penetration_sum_chart
)

def test_sum_graphs():
    """Test all sum graph generation functions"""
    
    print("Testing Sum Graph Generation...")
    print("=" * 50)
    
    # Sample market intelligence data
    market_intel = {
        'market_size': 15000,
        'competition_level': 'Medium',
        'risk_level': 'Low',
        'risk_score': 25.0,
        'seasonal_peak': 'Q3',
        'growth_potential': 15.5,
        'market_share': 28.0,
        'logistics_efficiency': 88.0,
        'optimal_price_range': {'min': 120.0, 'max': 180.0},
        'insights': [
            'Strong market demand detected',
            'Competitive pricing advantage',
            'Excellent logistics efficiency'
        ]
    }
    
    # Test parameters
    predicted_demand = 850
    product = "Electronics"
    country = "Germany"
    confidence = 0.85
    market_growth = 15.5
    delivery_days = 14
    
    print(f"Test Parameters:")
    print(f"  Product: {product}")
    print(f"  Country: {country}")
    print(f"  Predicted Demand: {predicted_demand}")
    print(f"  Market Growth: {market_growth}%")
    print(f"  Confidence: {confidence*100:.1f}%")
    print()
    
    # Test 1: Comprehensive Sum Graph
    print("1. Testing Comprehensive Sum Graph...")
    try:
        comprehensive_chart = generate_comprehensive_sum_graph(
            market_intel, predicted_demand, product, country, 
            confidence, market_growth, delivery_days
        )
        if comprehensive_chart:
            print("   ✓ Comprehensive Sum Graph generated successfully")
            print(f"   ✓ Chart data length: {len(comprehensive_chart)} characters")
        else:
            print("   ✗ Failed to generate Comprehensive Sum Graph")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print()
    
    # Test 2: Quarterly Sum Analysis
    print("2. Testing Quarterly Sum Analysis...")
    try:
        quarterly_chart = generate_quarterly_sum_analysis(
            market_intel, predicted_demand, product, country, market_growth
        )
        if quarterly_chart:
            print("   ✓ Quarterly Sum Analysis generated successfully")
            print(f"   ✓ Chart data length: {len(quarterly_chart)} characters")
        else:
            print("   ✗ Failed to generate Quarterly Sum Analysis")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print()
    
    # Test 3: Market Penetration Sum Chart
    print("3. Testing Market Penetration Sum Chart...")
    try:
        penetration_chart = generate_market_penetration_sum_chart(
            market_intel, predicted_demand, product, country, confidence
        )
        if penetration_chart:
            print("   ✓ Market Penetration Sum Chart generated successfully")
            print(f"   ✓ Chart data length: {len(penetration_chart)} characters")
        else:
            print("   ✗ Failed to generate Market Penetration Sum Chart")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print()
    print("=" * 50)
    print("Sum Graph Testing Complete!")

if __name__ == "__main__":
    test_sum_graphs()