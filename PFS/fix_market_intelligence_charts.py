#!/usr/bin/env python3
"""
Fix for Market Intelligence Report Charts Generation
This script ensures that the Market Opportunity Analysis, Risk Assessment Matrix, 
Growth Projection Analysis, and Competitive Positioning charts are properly generated.
"""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import base64
from io import BytesIO

def generate_market_opportunity_chart(predicted_demand, product, country, market_growth=12):
    """Generate Market Opportunity Analysis chart"""
    try:
        plt.figure(figsize=(10, 6))
        
        # Generate 6-month forecast
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        base_growth = market_growth / 100
        
        # Calculate opportunity values with growth
        opportunity_values = []
        for i in range(6):
            growth_factor = 1 + (i * base_growth / 6)
            seasonal_factor = 1 + 0.1 * np.sin(i * np.pi / 3)
            value = predicted_demand * growth_factor * seasonal_factor
            opportunity_values.append(max(100, int(value)))
        
        # Create the chart
        plt.plot(months, opportunity_values, marker='o', linewidth=3, markersize=8, 
                color='#10b981', label='Market Opportunity')
        plt.fill_between(months, opportunity_values, alpha=0.3, color='#10b981')
        
        # Add peak annotation
        peak_idx = opportunity_values.index(max(opportunity_values))
        plt.annotate(f'Peak Opportunity\n{max(opportunity_values):,} units', 
                    xy=(peak_idx, max(opportunity_values)), 
                    xytext=(10, 20), textcoords='offset points',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7),
                    arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
        
        plt.title(f'Market Opportunity Analysis\n{product} → {country}', 
                 fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('Forecast Period', fontweight='bold')
        plt.ylabel('Market Opportunity (Units)', fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Add growth indicator
        plt.text(0.02, 0.98, f'Growth Rate: +{market_growth:.1f}%', 
                transform=plt.gca().transAxes, fontsize=10,
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8),
                verticalalignment='top')
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Market Opportunity chart error: {e}")
        return None

def generate_risk_assessment_chart(predicted_demand, product, country, confidence=0.8):
    """Generate Risk Assessment Matrix chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle(f'Risk Assessment Matrix\n{product} → {country}', 
                    fontsize=14, fontweight='bold')
        
        # 1. Risk Categories (Top Left)
        risk_categories = ['Market Risk', 'Financial Risk', 'Operational Risk', 'Political Risk']
        risk_scores = [30, 25, 20, 15] if confidence > 0.8 else [45, 35, 30, 25]
        colors = ['#ef4444' if score > 30 else '#f59e0b' if score > 20 else '#10b981' 
                 for score in risk_scores]
        
        bars = ax1.bar(risk_categories, risk_scores, color=colors, alpha=0.8)
        ax1.set_title('Risk Categories Assessment', fontweight='bold')
        ax1.set_ylabel('Risk Score (%)')
        ax1.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, score in zip(bars, risk_scores):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{score}%', ha='center', va='bottom', fontweight='bold')
        
        # 2. Risk vs Reward Matrix (Top Right)
        overall_risk = sum(risk_scores) / len(risk_scores)
        reward_score = min(100, (predicted_demand / 50) + (confidence * 30))
        
        ax2.scatter([overall_risk], [reward_score], s=300, c='#3b82f6', 
                   alpha=0.8, edgecolors='black', linewidth=2)
        
        # Add quadrant lines
        ax2.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
        ax2.axvline(x=30, color='gray', linestyle='--', alpha=0.5)
        
        # Quadrant labels
        ax2.text(15, 75, 'Low Risk\nHigh Reward', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))
        ax2.text(45, 75, 'High Risk\nHigh Reward', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
        ax2.text(15, 25, 'Low Risk\nLow Reward', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        ax2.text(45, 25, 'High Risk\nLow Reward', ha='center', va='center',
                bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
        
        ax2.set_xlim(0, 60)
        ax2.set_ylim(0, 100)
        ax2.set_xlabel('Risk Score (%)')
        ax2.set_ylabel('Reward Score (%)')
        ax2.set_title('Risk vs Reward Matrix', fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. Risk Mitigation Timeline (Bottom Left)
        months = ['Month 1', 'Month 3', 'Month 6', 'Month 12']
        risk_reduction = [overall_risk, overall_risk*0.85, overall_risk*0.65, overall_risk*0.45]
        
        ax3.plot(months, risk_reduction, 'ro-', linewidth=3, markersize=8)
        ax3.fill_between(months, risk_reduction, alpha=0.3, color='red')
        ax3.set_title('Risk Mitigation Timeline', fontweight='bold')
        ax3.set_ylabel('Risk Level (%)')
        ax3.tick_params(axis='x', rotation=45)
        ax3.grid(True, alpha=0.3)
        
        # 4. Risk Distribution (Bottom Right)
        risk_levels = ['Low Risk', 'Medium Risk', 'High Risk']
        risk_distribution = [60, 30, 10] if confidence > 0.8 else [30, 50, 20]
        colors_pie = ['#10b981', '#f59e0b', '#ef4444']
        
        wedges, texts, autotexts = ax4.pie(risk_distribution, labels=risk_levels, 
                                          autopct='%1.1f%%', colors=colors_pie, 
                                          startangle=90)
        ax4.set_title('Risk Distribution', fontweight='bold')
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Risk Assessment chart error: {e}")
        return None

def generate_growth_projection_chart(predicted_demand, product, country, market_growth=12):
    """Generate Growth Projection Analysis chart"""
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        fig.suptitle(f'Growth Projection Analysis\n{product} → {country}', 
                    fontsize=14, fontweight='bold')
        
        # 1. Quarterly Growth Projection (Left)
        quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024']
        base_growth = market_growth / 100
        
        quarterly_projections = []
        for i in range(4):
            growth_factor = (1 + base_growth) ** (i/4)
            seasonal_factor = [1.0, 1.1, 1.3, 1.1][i]  # Q3 peak
            projection = predicted_demand * growth_factor * seasonal_factor
            quarterly_projections.append(int(projection))
        
        bars = ax1.bar(quarters, quarterly_projections, color='#3b82f6', alpha=0.8)
        ax1.set_title('Quarterly Growth Projection', fontweight='bold')
        ax1.set_ylabel('Projected Demand (Units)')
        ax1.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, value in zip(bars, quarterly_projections):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(quarterly_projections)*0.01,
                    f'{value:,}', ha='center', va='bottom', fontweight='bold')
        
        # Add growth trend line
        ax1.plot(range(len(quarters)), quarterly_projections, 'ro-', 
                linewidth=2, markersize=6, alpha=0.7)
        
        # 2. Growth Rate Comparison (Right)
        categories = ['Your Product', 'Market Average', 'Top Competitor', 'Industry Leader']
        growth_rates = [
            market_growth,
            market_growth * 0.8,
            market_growth * 1.1,
            market_growth * 1.3
        ]
        colors = ['#10b981', '#6b7280', '#f59e0b', '#ef4444']
        
        bars2 = ax2.bar(categories, growth_rates, color=colors, alpha=0.8)
        ax2.set_title('Growth Rate Comparison', fontweight='bold')
        ax2.set_ylabel('Growth Rate (%)')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, rate in zip(bars2, growth_rates):
            ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(growth_rates)*0.01,
                    f'{rate:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # Add benchmark line
        ax2.axhline(y=market_growth, color='red', linestyle='--', alpha=0.7, 
                   label=f'Your Target: {market_growth:.1f}%')
        ax2.legend()
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Growth Projection chart error: {e}")
        return None

def generate_competitive_positioning_chart(predicted_demand, product, country, market_share=25):
    """Generate Competitive Positioning chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle(f'Competitive Positioning\n{product} → {country}', 
                    fontsize=14, fontweight='bold')
        
        # 1. Market Share Distribution (Top Left)
        companies = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B', 'Others']
        market_shares = [market_share, 30, 20, 15, 10]
        colors = ['#10b981', '#ef4444', '#f59e0b', '#8b5cf6', '#6b7280']
        
        wedges, texts, autotexts = ax1.pie(market_shares, labels=companies, 
                                          autopct='%1.1f%%', colors=colors, 
                                          startangle=90)
        ax1.set_title('Market Share Distribution', fontweight='bold')
        
        # 2. Competitive Strengths (Top Right)
        strengths = ['Price', 'Quality', 'Innovation', 'Service', 'Brand']
        your_scores = [75, 85, 80, 90, 70]
        competitor_avg = [80, 75, 70, 75, 85]
        
        x = np.arange(len(strengths))
        width = 0.35
        
        bars1 = ax2.bar(x - width/2, your_scores, width, label='Your Product', 
                       color='#10b981', alpha=0.8)
        bars2 = ax2.bar(x + width/2, competitor_avg, width, label='Competitors Avg', 
                       color='#ef4444', alpha=0.8)
        
        ax2.set_title('Competitive Strengths', fontweight='bold')
        ax2.set_ylabel('Score (0-100)')
        ax2.set_xticks(x)
        ax2.set_xticklabels(strengths, rotation=45)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 3. Market Position Matrix (Bottom Left)
        # Market share vs Growth rate
        companies_pos = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B']
        market_share_pos = [market_share, 30, 20, 15]
        growth_rates = [12, 8, 15, 10]
        colors_scatter = ['#10b981', '#ef4444', '#f59e0b', '#8b5cf6']
        
        for i, (company, share, growth, color) in enumerate(zip(companies_pos, market_share_pos, growth_rates, colors_scatter)):
            ax3.scatter(share, growth, s=share*10, c=color, alpha=0.7, 
                       edgecolors='black', linewidth=1)
            ax3.annotate(company, (share, growth), xytext=(5, 5), 
                        textcoords='offset points', fontsize=9)
        
        ax3.set_xlabel('Market Share (%)')
        ax3.set_ylabel('Growth Rate (%)')
        ax3.set_title('Market Position Matrix', fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # 4. Competitive Advantage Radar (Bottom Right)
        categories = ['Price\nCompetitiveness', 'Product\nQuality', 'Market\nPresence', 
                     'Innovation', 'Customer\nService']
        scores = [75, 85, market_share*2, 80, 90]
        
        # Radar chart
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        scores += scores[:1]  # Complete the circle
        angles += angles[:1]
        
        ax4 = plt.subplot(2, 2, 4, projection='polar')
        ax4.plot(angles, scores, 'o-', linewidth=2, color='#10b981')
        ax4.fill(angles, scores, alpha=0.25, color='#10b981')
        ax4.set_xticks(angles[:-1])
        ax4.set_xticklabels(categories)
        ax4.set_ylim(0, 100)
        ax4.set_title('Competitive Advantage', fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Competitive Positioning chart error: {e}")
        return None

def generate_all_market_intelligence_charts(predicted_demand, product, country, market_growth=12, confidence=0.8, market_share=25):
    """Generate all four Market Intelligence Report charts"""
    charts = {}
    
    print("Generating Market Intelligence Report Charts...")
    
    # Generate Market Opportunity Analysis
    try:
        market_opportunity = generate_market_opportunity_chart(predicted_demand, product, country, market_growth)
        if market_opportunity:
            charts['market_opportunity'] = market_opportunity
            print("✓ Market Opportunity Analysis generated")
        else:
            print("✗ Market Opportunity Analysis failed")
    except Exception as e:
        print(f"✗ Market Opportunity Analysis error: {e}")
    
    # Generate Risk Assessment Matrix
    try:
        risk_assessment = generate_risk_assessment_chart(predicted_demand, product, country, confidence)
        if risk_assessment:
            charts['risk_assessment'] = risk_assessment
            print("✓ Risk Assessment Matrix generated")
        else:
            print("✗ Risk Assessment Matrix failed")
    except Exception as e:
        print(f"✗ Risk Assessment Matrix error: {e}")
    
    # Generate Growth Projection Analysis
    try:
        growth_projection = generate_growth_projection_chart(predicted_demand, product, country, market_growth)
        if growth_projection:
            charts['growth_projection'] = growth_projection
            print("✓ Growth Projection Analysis generated")
        else:
            print("✗ Growth Projection Analysis failed")
    except Exception as e:
        print(f"✗ Growth Projection Analysis error: {e}")
    
    # Generate Competitive Positioning
    try:
        competitive_positioning = generate_competitive_positioning_chart(predicted_demand, product, country, market_share)
        if competitive_positioning:
            charts['competitive_positioning'] = competitive_positioning
            print("✓ Competitive Positioning generated")
        else:
            print("✗ Competitive Positioning failed")
    except Exception as e:
        print(f"✗ Competitive Positioning error: {e}")
    
    print(f"Generated {len(charts)} Market Intelligence Report charts")
    return charts

if __name__ == "__main__":
    # Test the chart generation
    test_charts = generate_all_market_intelligence_charts(
        predicted_demand=1000,
        product="Electronics",
        country="USA",
        market_growth=15.5,
        confidence=0.85,
        market_share=28
    )
    
    print(f"\nTest Results:")
    for chart_name, chart_data in test_charts.items():
        if chart_data:
            print(f"✓ {chart_name}: {len(chart_data)} characters")
        else:
            print(f"✗ {chart_name}: Failed")