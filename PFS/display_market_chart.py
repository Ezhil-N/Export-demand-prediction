#!/usr/bin/env python3
"""
Display Market Intelligence Report Charts
"""

import matplotlib.pyplot as plt
from market_intelligence_charts import MarketIntelligenceCharts
import base64
from io import BytesIO

def main():
    # Sample data
    product = "Electronics"
    country = "Germany" 
    predicted_demand = 15000
    delivery_days = 14
    confidence = 0.85
    market_growth = 12.5
    
    print("Creating Market Intelligence Chart...")
    
    # Create chart generator
    chart_gen = MarketIntelligenceCharts()
    
    # Generate Market Opportunity Dashboard
    chart_b64 = chart_gen.create_market_opportunity_dashboard(
        product, country, predicted_demand, confidence, market_growth
    )
    
    if chart_b64:
        # Save chart as image file
        img_data = base64.b64decode(chart_b64)
        with open('market_opportunity_dashboard.png', 'wb') as f:
            f.write(img_data)
        print("✅ Market Opportunity Dashboard saved as 'market_opportunity_dashboard.png'")
    
    # Generate Demand Forecast Chart
    chart_b64 = chart_gen.create_demand_forecast_chart(
        product, country, predicted_demand, market_growth
    )
    
    if chart_b64:
        img_data = base64.b64decode(chart_b64)
        with open('demand_forecast_chart.png', 'wb') as f:
            f.write(img_data)
        print("✅ Demand Forecast Chart saved as 'demand_forecast_chart.png'")
    
    # Generate Risk Assessment Chart
    chart_b64 = chart_gen.create_risk_assessment_chart(
        product, country, confidence, delivery_days
    )
    
    if chart_b64:
        img_data = base64.b64decode(chart_b64)
        with open('risk_assessment_chart.png', 'wb') as f:
            f.write(img_data)
        print("✅ Risk Assessment Chart saved as 'risk_assessment_chart.png'")
    
    print("\n📊 Market Intelligence Report Charts Generated Successfully!")
    print("Charts available:")
    print("1. Market Opportunity Dashboard - Shows market size, opportunity score, segments")
    print("2. Demand Forecast Chart - Shows monthly forecasts, growth rates, scenarios")
    print("3. Risk Assessment Chart - Shows risk matrix, mitigation strategies")

if __name__ == "__main__":
    main()