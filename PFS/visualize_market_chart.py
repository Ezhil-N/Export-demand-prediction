#!/usr/bin/env python3
"""
Visualize Market Intelligence Report Charts
"""

import matplotlib.pyplot as plt
from market_intelligence_charts import generate_market_intelligence_charts
import base64
from io import BytesIO

def display_chart(chart_b64, title):
    """Display a base64 encoded chart"""
    if chart_b64:
        # Decode base64 to image
        img_data = base64.b64decode(chart_b64)
        img = plt.imread(BytesIO(img_data), format='png')
        
        # Display the image
        plt.figure(figsize=(12, 8))
        plt.imshow(img)
        plt.axis('off')
        plt.title(title, fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.show()
    else:
        print(f"Failed to generate {title}")

def main():
    # Sample data for demonstration
    product = "Electronics"
    country = "Germany"
    predicted_demand = 15000
    delivery_days = 14
    confidence = 0.85
    market_growth = 12.5
    
    print("Generating Market Intelligence Report Charts...")
    
    # Generate all charts
    charts = generate_market_intelligence_charts(
        product, country, predicted_demand, delivery_days, confidence, market_growth
    )
    
    # Display Market Opportunity Dashboard
    if 'market_opportunity' in charts:
        print("\nDisplaying Market Opportunity Dashboard...")
        display_chart(charts['market_opportunity'], "Market Opportunity Dashboard")
    
    # Display Demand Forecast Chart
    if 'demand_forecast' in charts:
        print("\nDisplaying Demand Forecast Chart...")
        display_chart(charts['demand_forecast'], "Demand Forecast Analysis")
    
    # Display Risk Assessment Chart
    if 'risk_assessment' in charts:
        print("\nDisplaying Risk Assessment Chart...")
        display_chart(charts['risk_assessment'], "Risk Assessment Matrix")
    
    print(f"\nGenerated {len([c for c in charts.values() if c])} charts successfully!")
    print("Available charts:", list(charts.keys()))

if __name__ == "__main__":
    main()