# -*- coding: utf-8 -*-
"""
Test Market Intelligence Charts
Quick test to verify chart generation and display chart info
"""

from market_intelligence_charts import generate_market_intelligence_charts

def test_charts():
    """Test chart generation with sample data"""
    
    # Test data
    product = "Automotive Parts"
    country = "Japan"
    predicted_demand = 8500
    delivery_days = 18
    confidence = 0.78
    market_growth = 15.2
    
    print("Testing Market Intelligence Charts Generation")
    print("=" * 50)
    print(f"Product: {product}")
    print(f"Market: {country}")
    print(f"Demand: {predicted_demand:,}")
    print(f"Delivery: {delivery_days} days")
    print(f"Confidence: {confidence*100:.1f}%")
    print(f"Growth: {market_growth}%")
    print("=" * 50)
    
    # Generate charts
    charts = generate_market_intelligence_charts(
        product, country, predicted_demand, 
        delivery_days, confidence, market_growth
    )
    
    print("\nGenerated Charts:")
    print("-" * 30)
    
    chart_descriptions = {
        'market_opportunity': 'Market Opportunity Dashboard - Comprehensive market analysis',
        'demand_forecast': 'Demand Forecast Analysis - Monthly/quarterly predictions',
        'risk_assessment': 'Risk Assessment Matrix - Risk analysis and mitigation',
        'competitive_analysis': 'Competitive Analysis - Market positioning and competition',
        'supply_chain': 'Supply Chain Analytics - Logistics and performance metrics',
        'growth_projection': 'Growth Projection - Revenue and market penetration',
        'revenue_optimization': 'Revenue Optimization - Pricing and channel analysis',
        'intelligence_summary': 'Intelligence Summary - Complete dashboard overview'
    }
    
    for chart_key, chart_data in charts.items():
        if chart_data:
            description = chart_descriptions.get(chart_key, 'Chart description')
            data_size = len(chart_data) if chart_data else 0
            print(f"✓ {chart_key.replace('_', ' ').title()}")
            print(f"  {description}")
            print(f"  Data size: {data_size:,} characters")
            print()
        else:
            print(f"✗ {chart_key.replace('_', ' ').title()} - Failed to generate")
    
    successful = len([c for c in charts.values() if c])
    print(f"Result: {successful}/{len(charts)} charts generated successfully")
    
    if successful > 0:
        print("\nIntegration Example:")
        print("HTML: <img src='data:image/png;base64,{chart_data}' />")
        print("Flask: return render_template('dashboard.html', charts=charts)")
    
    return charts

if __name__ == "__main__":
    test_charts()