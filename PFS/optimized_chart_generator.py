"""
Optimized Chart Generator for Market Intelligence Reports
Integrates with existing chart generation system for better performance
"""

import time
from chart_optimization import chart_optimizer, chart_tracker, generate_chart_with_cleanup, get_priority_charts

@generate_chart_with_cleanup
def generate_optimized_market_intelligence_charts(market_intel, product, country, predicted_demand, delivery_days, confidence):
    """
    Optimized chart generation with caching and performance tracking
    """
    start_time = time.time()
    
    # Generate cache key
    cache_key = chart_optimizer.generate_cache_key(
        product, country, predicted_demand, delivery_days, confidence
    )
    
    # Try to get cached charts first
    cached_charts = chart_optimizer.get_cached_chart(cache_key)
    if cached_charts:
        print(f"Using cached charts for {product} → {country}")
        return cached_charts
    
    # Get priority charts based on market conditions
    priority_chart_types = get_priority_charts(market_intel, predicted_demand, confidence)
    
    charts = {}
    
    # Generate charts in priority order
    for chart_type in priority_chart_types:
        chart_start = time.time()
        success = False
        
        try:
            chart_data = None
            
            if chart_type == 'ai_dashboard':
                from ai_chart_generator import ai_chart_generator
                chart_data = ai_chart_generator.generate_market_intelligence_dashboard(
                    market_intel, product, country, predicted_demand, delivery_days, confidence
                )
            
            elif chart_type == 'market_intelligence_main':
                from app import generate_market_intelligence_graph
                chart_data = generate_market_intelligence_graph(
                    [], predicted_demand, product, country, confidence, 
                    market_intel.get('growth_potential', 12)
                )
            
            elif chart_type == 'trend_analysis':
                from ai_chart_generator import ai_chart_generator
                chart_data = ai_chart_generator.generate_trend_analysis_chart(
                    market_intel, product, country, predicted_demand, confidence
                )
            
            elif chart_type == 'growth_projection':
                from app import create_ai_market_chart
                chart_data = create_ai_market_chart(
                    market_intel, predicted_demand, product, country, 'growth'
                )
            
            elif chart_type == 'risk_assessment':
                from app import create_ai_market_chart
                chart_data = create_ai_market_chart(
                    market_intel, predicted_demand, product, country, 'risk'
                )
            
            elif chart_type == 'competitive_positioning':
                from app import create_ai_market_chart
                chart_data = create_ai_market_chart(
                    market_intel, predicted_demand, product, country, 'competition'
                )
            
            elif chart_type == 'supply_chain_analytics':
                from app import generate_supply_chain_analytics
                chart_data = generate_supply_chain_analytics(
                    product, country, delivery_days, predicted_demand
                )
            
            elif chart_type == 'ml_analytics_dashboard':
                from app import generate_ml_analytics_dashboard
                chart_data = generate_ml_analytics_dashboard(
                    predicted_demand, delivery_days, confidence, product, country,
                    market_intel.get('growth_potential', 12)
                )
            
            else:
                # Fallback to simple chart
                from app import create_simple_chart
                chart_data = create_simple_chart(
                    predicted_demand, product, country, chart_type.replace('_', ' ').title()
                )
            
            if chart_data:
                charts[chart_type] = chart_data
                success = True
                print(f"Generated {chart_type} chart successfully")
            else:
                print(f"Failed to generate {chart_type} chart")
                
        except Exception as e:
            print(f"Error generating {chart_type}: {e}")
        
        # Track performance
        chart_duration = time.time() - chart_start
        chart_tracker.track_generation(chart_type, success, chart_duration)
        
        # Stop if we have enough charts and performance is suffering
        if len(charts) >= 4 and chart_duration > 2.0:
            print(f"Stopping chart generation due to performance concerns")
            break
    
    # Cache the generated charts
    if charts:
        chart_optimizer.cache_charts(cache_key, charts)
    
    total_time = time.time() - start_time
    print(f"Generated {len(charts)} charts in {total_time:.2f} seconds")
    
    return charts

def get_chart_generation_status():
    """Get current chart generation performance status"""
    return {
        'performance_report': chart_tracker.get_performance_report(),
        'cache_stats': {
            'cache_dir': chart_optimizer.cache_dir,
            'cache_enabled': True
        }
    }

def clear_chart_cache():
    """Clear the chart cache"""
    import os
    import shutil
    
    try:
        if os.path.exists(chart_optimizer.cache_dir):
            shutil.rmtree(chart_optimizer.cache_dir)
            os.makedirs(chart_optimizer.cache_dir, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error clearing cache: {e}")
        return False

# Integration function for existing app.py
def integrate_optimized_charts(market_intel, product, country, predicted_demand, delivery_days, confidence):
    """
    Drop-in replacement for existing chart generation in app.py
    """
    try:
        # Use optimized chart generation
        optimized_charts = generate_optimized_market_intelligence_charts(
            market_intel, product, country, predicted_demand, delivery_days, confidence
        )
        
        # Ensure we have minimum required charts
        required_charts = ['ai_dashboard', 'market_intelligence_main']
        
        for required_chart in required_charts:
            if required_chart not in optimized_charts or not optimized_charts[required_chart]:
                print(f"Generating fallback for missing {required_chart}")
                
                # Generate fallback chart
                from app import create_simple_chart
                fallback_chart = create_simple_chart(
                    predicted_demand, product, country, required_chart.replace('_', ' ').title()
                )
                
                if fallback_chart:
                    optimized_charts[required_chart] = fallback_chart
        
        return optimized_charts
        
    except Exception as e:
        print(f"Optimized chart generation failed: {e}")
        
        # Fallback to basic charts
        from app import create_simple_chart
        return {
            'market_opportunity': create_simple_chart(predicted_demand, product, country, "Market Opportunity"),
            'risk_assessment': create_simple_chart(predicted_demand, product, country, "Risk Assessment"),
            'growth_projection': create_simple_chart(predicted_demand, product, country, "Growth Projection"),
            'competitive_positioning': create_simple_chart(predicted_demand, product, country, "Competitive Positioning")
        }