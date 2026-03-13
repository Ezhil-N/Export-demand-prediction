"""
Chart Generation Optimization Module
Provides performance improvements for Market Intelligence Report Charts
"""

import asyncio
import concurrent.futures
from functools import lru_cache
import hashlib
import json
import os
from datetime import datetime, timedelta

class ChartOptimizer:
    def __init__(self, cache_dir="chart_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
    def generate_cache_key(self, product, country, predicted_demand, delivery_days, confidence):
        """Generate unique cache key for chart parameters"""
        params = f"{product}_{country}_{predicted_demand}_{delivery_days}_{confidence:.2f}"
        return hashlib.md5(params.encode()).hexdigest()
    
    @lru_cache(maxsize=100)
    def get_cached_chart(self, cache_key):
        """Retrieve cached chart if available and not expired"""
        cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    cached_data = json.load(f)
                
                # Check if cache is still valid (1 hour expiry)
                cache_time = datetime.fromisoformat(cached_data['timestamp'])
                if datetime.now() - cache_time < timedelta(hours=1):
                    return cached_data['charts']
            except Exception as e:
                print(f"Cache read error: {e}")
        return None
    
    def cache_charts(self, cache_key, charts):
        """Cache generated charts"""
        try:
            cache_data = {
                'timestamp': datetime.now().isoformat(),
                'charts': charts
            }
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.json")
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f)
        except Exception as e:
            print(f"Cache write error: {e}")
    
    async def generate_charts_async(self, chart_generators, market_intel, product, country, predicted_demand, delivery_days, confidence):
        """Generate charts asynchronously for better performance"""
        loop = asyncio.get_event_loop()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            tasks = []
            
            for chart_type, generator_func in chart_generators.items():
                task = loop.run_in_executor(
                    executor, 
                    generator_func, 
                    market_intel, product, country, predicted_demand, delivery_days, confidence
                )
                tasks.append((chart_type, task))
            
            charts = {}
            for chart_type, task in tasks:
                try:
                    chart_data = await task
                    if chart_data:
                        charts[chart_type] = chart_data
                except Exception as e:
                    print(f"Async chart generation error for {chart_type}: {e}")
                    charts[chart_type] = None
            
            return charts

# Memory optimization for matplotlib
def optimize_matplotlib_memory():
    """Optimize matplotlib for better memory usage"""
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    
    import matplotlib.pyplot as plt
    plt.ioff()  # Turn off interactive mode
    
    # Set memory-efficient defaults
    plt.rcParams['figure.max_open_warning'] = 5
    plt.rcParams['savefig.dpi'] = 100  # Reduce from 150 to save memory
    plt.rcParams['figure.figsize'] = [10, 6]  # Smaller default size

# Chart generation wrapper with memory management
def generate_chart_with_cleanup(chart_function):
    """Decorator to ensure proper matplotlib cleanup"""
    def wrapper(*args, **kwargs):
        import matplotlib.pyplot as plt
        try:
            result = chart_function(*args, **kwargs)
            return result
        except Exception as e:
            print(f"Chart generation error: {e}")
            return None
        finally:
            plt.close('all')  # Ensure all figures are closed
            
    return wrapper

# Priority-based chart generation
def get_priority_charts(market_intel, predicted_demand, confidence):
    """Return charts in priority order based on market conditions"""
    priority_charts = []
    
    # Always include core charts
    priority_charts.extend(['ai_dashboard', 'market_intelligence_main'])
    
    # Add charts based on market conditions
    growth_rate = market_intel.get('growth_potential', 12)
    risk_score = market_intel.get('risk_score', 30)
    
    if growth_rate >= 15 and risk_score < 40:
        # High opportunity market
        priority_charts.extend(['growth_projection', 'market_expansion_analysis'])
    elif risk_score > 60:
        # High risk market
        priority_charts.extend(['risk_assessment', 'supply_chain_analytics'])
    else:
        # Balanced market
        priority_charts.extend(['competitive_positioning', 'trend_analysis'])
    
    # Add supplementary charts if performance allows
    if predicted_demand > 1000:
        priority_charts.append('ml_analytics_dashboard')
    
    if confidence > 0.8:
        priority_charts.append('revenue_optimization')
    
    return priority_charts[:6]  # Limit to 6 charts for performance

# Chart generation status tracker
class ChartGenerationTracker:
    def __init__(self):
        self.generation_stats = {}
        
    def track_generation(self, chart_type, success, duration):
        """Track chart generation performance"""
        if chart_type not in self.generation_stats:
            self.generation_stats[chart_type] = {
                'success_count': 0,
                'failure_count': 0,
                'avg_duration': 0,
                'total_duration': 0
            }
        
        stats = self.generation_stats[chart_type]
        
        if success:
            stats['success_count'] += 1
        else:
            stats['failure_count'] += 1
            
        stats['total_duration'] += duration
        total_attempts = stats['success_count'] + stats['failure_count']
        stats['avg_duration'] = stats['total_duration'] / total_attempts
        
    def get_reliability_score(self, chart_type):
        """Get reliability score for a chart type"""
        if chart_type not in self.generation_stats:
            return 1.0
            
        stats = self.generation_stats[chart_type]
        total_attempts = stats['success_count'] + stats['failure_count']
        
        if total_attempts == 0:
            return 1.0
            
        return stats['success_count'] / total_attempts
    
    def get_performance_report(self):
        """Get performance report for all chart types"""
        report = {}
        for chart_type, stats in self.generation_stats.items():
            total_attempts = stats['success_count'] + stats['failure_count']
            reliability = stats['success_count'] / total_attempts if total_attempts > 0 else 0
            
            report[chart_type] = {
                'reliability': reliability,
                'avg_duration': stats['avg_duration'],
                'total_attempts': total_attempts
            }
        
        return report

# Global instances
chart_optimizer = ChartOptimizer()
chart_tracker = ChartGenerationTracker()

# Initialize matplotlib optimization
optimize_matplotlib_memory()