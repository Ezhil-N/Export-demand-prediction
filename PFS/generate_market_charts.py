# -*- coding: utf-8 -*-
"""
Generate Market Intelligence Report Charts
Simple script to create comprehensive market analysis charts
"""

from market_intelligence_charts import generate_market_intelligence_charts
import os

def main():
    """Generate sample market intelligence charts"""
    
    # Sample data
    product = "Electronics Components"
    country = "Germany" 
    predicted_demand = 15000
    delivery_days = 14
    confidence = 0.85
    market_growth = 12.5
    
    print("Generating Market Intelligence Report Charts...")
    print(f"Product: {product}")
    print(f"Target Market: {country}")
    print(f"Predicted Demand: {predicted_demand:,} units")
    print(f"Delivery Time: {delivery_days} days")
    print(f"Confidence: {confidence*100:.1f}%")
    print(f"Market Growth: {market_growth}%")
    print("-" * 50)
    
    # Generate all charts
    charts = generate_market_intelligence_charts(
        product=product,
        country=country, 
        predicted_demand=predicted_demand,
        delivery_days=delivery_days,
        confidence=confidence,
        market_growth=market_growth
    )
    
    # Display results
    print("\nChart Generation Results:")
    print("-" * 30)
    
    for chart_name, chart_data in charts.items():
        status = "Generated" if chart_data else "Failed"
        print(f"{chart_name.replace('_', ' ').title()}: {status}")
    
    successful_charts = len([c for c in charts.values() if c])
    print(f"\nSuccessfully generated {successful_charts}/{len(charts)} charts")
    
    if successful_charts > 0:
        print("\nCharts are ready for integration into your web application!")
        print("   Each chart is encoded as base64 and can be displayed as:")
        print("   <img src='data:image/png;base64,{chart_data}' />")
    
    return charts

if __name__ == "__main__":
    main()