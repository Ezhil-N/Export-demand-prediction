import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from io import BytesIO
import base64
import pandas as pd

plt.style.use('default')
sns.set_palette("husl")

def generate_market_opportunity_chart(product, country, predicted_demand):
    """Generate Market Opportunity Analysis chart"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Sample market data
    markets = ['USA', 'Germany', 'UK', 'France', 'Japan', country]
    opportunities = [850, 720, 650, 580, 520, predicted_demand]
    colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4']
    
    bars = ax.bar(markets, opportunities, color=colors, alpha=0.8)
    
    # Highlight target country
    target_idx = markets.index(country)
    bars[target_idx].set_color('#ff6b6b')
    bars[target_idx].set_alpha(1.0)
    
    ax.set_title(f'Market Opportunity Analysis - {product}', fontsize=16, fontweight='bold', pad=20)
    ax.set_ylabel('Market Opportunity Score', fontsize=12)
    ax.set_xlabel('Target Markets', fontsize=12)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 10,
                f'{int(height)}', ha='center', va='bottom', fontweight='bold')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Convert to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    chart_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{chart_data}"

def generate_risk_assessment_matrix(country, delivery_days):
    """Generate Risk Assessment Matrix chart"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Risk factors
    risks = ['Political Risk', 'Economic Risk', 'Currency Risk', 'Logistics Risk', 'Regulatory Risk']
    impact = [3, 4, 2, delivery_days/10, 3]  # Scale delivery days to risk level
    probability = [2, 3, 4, 3, 2]
    
    # Create scatter plot
    colors = ['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6']
    sizes = [i*p*50 for i, p in zip(impact, probability)]
    
    scatter = ax.scatter(probability, impact, s=sizes, c=colors, alpha=0.7, edgecolors='black', linewidth=2)
    
    # Add labels
    for i, risk in enumerate(risks):
        ax.annotate(risk, (probability[i], impact[i]), 
                   xytext=(5, 5), textcoords='offset points', fontweight='bold')
    
    ax.set_xlabel('Probability', fontsize=12, fontweight='bold')
    ax.set_ylabel('Impact', fontsize=12, fontweight='bold')
    ax.set_title(f'Risk Assessment Matrix - {country}', fontsize=16, fontweight='bold', pad=20)
    
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    ax.grid(True, alpha=0.3)
    
    # Add risk zones
    ax.axhspan(0, 2, alpha=0.1, color='green', label='Low Risk')
    ax.axhspan(2, 3.5, alpha=0.1, color='yellow', label='Medium Risk')
    ax.axhspan(3.5, 5, alpha=0.1, color='red', label='High Risk')
    
    ax.legend()
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    chart_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{chart_data}"

def generate_growth_projection_chart(product, timeframe, predicted_demand):
    """Generate Growth Projection Analysis chart"""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Generate projection data
    months = list(range(1, int(timeframe) + 1))
    base_demand = predicted_demand
    
    # Different growth scenarios
    optimistic = [base_demand * (1 + 0.15 * m) for m in months]
    realistic = [base_demand * (1 + 0.08 * m) for m in months]
    pessimistic = [base_demand * (1 + 0.03 * m) for m in months]
    
    ax.plot(months, optimistic, 'g-', linewidth=3, marker='o', label='Optimistic (15% growth)', markersize=8)
    ax.plot(months, realistic, 'b-', linewidth=3, marker='s', label='Realistic (8% growth)', markersize=8)
    ax.plot(months, pessimistic, 'r-', linewidth=3, marker='^', label='Pessimistic (3% growth)', markersize=8)
    
    # Fill areas
    ax.fill_between(months, optimistic, realistic, alpha=0.2, color='green')
    ax.fill_between(months, realistic, pessimistic, alpha=0.2, color='orange')
    
    ax.set_title(f'Growth Projection Analysis - {product}', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('Months', fontsize=12, fontweight='bold')
    ax.set_ylabel('Projected Demand', fontsize=12, fontweight='bold')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    
    # Add annotations
    ax.annotate(f'Current: {base_demand}', xy=(1, base_demand), xytext=(2, base_demand * 1.2),
                arrowprops=dict(arrowstyle='->', color='black'), fontweight='bold')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    chart_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{chart_data}"

def generate_competitive_positioning_chart(product, country):
    """Generate Competitive Positioning chart"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Sample competitor data
    competitors = ['Your Product', 'Competitor A', 'Competitor B', 'Competitor C', 'Competitor D']
    market_share = [25, 30, 20, 15, 10]
    quality_score = [8.5, 7.8, 8.2, 7.0, 6.5]
    
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57']
    
    # Create bubble chart
    sizes = [share * 20 for share in market_share]
    scatter = ax.scatter(market_share, quality_score, s=sizes, c=colors, alpha=0.7, edgecolors='black', linewidth=2)
    
    # Add labels
    for i, comp in enumerate(competitors):
        ax.annotate(comp, (market_share[i], quality_score[i]), 
                   xytext=(5, 5), textcoords='offset points', fontweight='bold')
    
    ax.set_xlabel('Market Share (%)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Quality Score', fontsize=12, fontweight='bold')
    ax.set_title(f'Competitive Positioning - {product} in {country}', fontsize=16, fontweight='bold', pad=20)
    
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 40)
    ax.set_ylim(5, 10)
    
    # Add quadrant lines
    ax.axhline(y=7.5, color='gray', linestyle='--', alpha=0.5)
    ax.axvline(x=20, color='gray', linestyle='--', alpha=0.5)
    
    # Add quadrant labels
    ax.text(35, 9.5, 'Leaders', fontsize=12, fontweight='bold', ha='center')
    ax.text(35, 6, 'Challengers', fontsize=12, fontweight='bold', ha='center')
    ax.text(5, 9.5, 'Niche Players', fontsize=12, fontweight='bold', ha='center')
    ax.text(5, 6, 'Followers', fontsize=12, fontweight='bold', ha='center')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    chart_data = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return f"data:image/png;base64,{chart_data}"

def generate_all_charts(product, country, predicted_demand, delivery_days, timeframe):
    """Generate all market intelligence charts"""
    return {
        'market_opportunity': generate_market_opportunity_chart(product, country, predicted_demand),
        'risk_assessment': generate_risk_assessment_matrix(country, delivery_days),
        'growth_projection': generate_growth_projection_chart(product, timeframe, predicted_demand),
        'competitive_positioning': generate_competitive_positioning_chart(product, country)
    }