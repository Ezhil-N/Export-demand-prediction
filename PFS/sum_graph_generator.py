#!/usr/bin/env python3
"""
Sum Graph Generator for Market Intelligence Report Charts
Using matplotlib to create comprehensive sum graphs during prediction
"""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import base64
from io import BytesIO
import seaborn as sns

# Set style for better visualization
plt.style.use('default')
sns.set_palette("husl")

def generate_comprehensive_sum_graph(market_intel, predicted_demand, product, country, confidence, market_growth, delivery_days):
    """
    Generate comprehensive sum graph showing cumulative data across multiple dimensions
    during prediction in Market Intelligence Report Charts
    """
    try:
        # Create figure with multiple subplots for comprehensive sum analysis
        fig = plt.figure(figsize=(20, 14))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # Main title
        fig.suptitle(f'Comprehensive Sum Analysis - Market Intelligence Report\n{product} → {country}', 
                    fontsize=18, fontweight='bold', y=0.95)
        
        # 1. Cumulative Demand Forecast Sum (Top Left - spans 2 columns)
        ax1 = fig.add_subplot(gs[0, :2])
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        # Generate monthly demand data
        monthly_demand = []
        cumulative_sum = []
        running_total = 0
        
        for i in range(12):
            # Calculate monthly demand with growth and seasonality
            base_growth = market_growth / 100 if market_growth else 0.12
            seasonal_factor = 1 + 0.15 * np.sin(2 * np.pi * i / 12)  # Seasonal variation
            monthly_value = predicted_demand * (1 + i * base_growth / 12) * seasonal_factor
            monthly_value = max(100, int(monthly_value))
            
            monthly_demand.append(monthly_value)
            running_total += monthly_value
            cumulative_sum.append(running_total)
        
        # Plot monthly demand bars
        bars = ax1.bar(months, monthly_demand, alpha=0.7, color='lightblue', 
                      label='Monthly Demand', edgecolor='navy', linewidth=1)
        
        # Plot cumulative sum line
        ax1_twin = ax1.twinx()
        line = ax1_twin.plot(months, cumulative_sum, 'o-', linewidth=3, markersize=8, 
                            color='red', label='Cumulative Sum')
        
        # Add value labels on bars
        for bar, value in zip(bars, monthly_demand):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(monthly_demand)*0.01,
                    f'{value:,}', ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Add cumulative sum labels
        for i, (month, cum_val) in enumerate(zip(months, cumulative_sum)):
            if i % 2 == 0:  # Show every other label to avoid crowding
                ax1_twin.annotate(f'{cum_val:,}', (i, cum_val), xytext=(0, 10),
                                textcoords='offset points', ha='center', fontweight='bold',
                                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
        
        ax1.set_title('Cumulative Demand Forecast Sum', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Monthly Demand (Units)', fontweight='bold', color='blue')
        ax1_twin.set_ylabel('Cumulative Sum (Units)', fontweight='bold', color='red')
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # Combine legends
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax1_twin.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        # 2. Revenue Sum Analysis (Top Right - spans 2 columns)
        ax2 = fig.add_subplot(gs[0, 2:])
        
        # Calculate revenue data
        price_range = market_intel.get('optimal_price_range', {'min': 100, 'max': 200})
        avg_price = (price_range['min'] + price_range['max']) / 2
        
        monthly_revenue = [demand * avg_price for demand in monthly_demand]
        cumulative_revenue = []
        revenue_total = 0
        
        for rev in monthly_revenue:
            revenue_total += rev
            cumulative_revenue.append(revenue_total)
        
        # Create stacked area chart for revenue sum
        ax2.fill_between(months, cumulative_revenue, alpha=0.6, color='green', label='Cumulative Revenue')
        ax2.plot(months, cumulative_revenue, 'go-', linewidth=3, markersize=6, label='Revenue Growth')
        
        # Add quarterly sum markers
        quarterly_sums = [
            sum(cumulative_revenue[0:3]),   # Q1
            sum(cumulative_revenue[3:6]),   # Q2
            sum(cumulative_revenue[6:9]),   # Q3
            sum(cumulative_revenue[9:12])   # Q4
        ]
        
        quarter_positions = [2, 5, 8, 11]  # March, June, September, December
        for pos, q_sum in zip(quarter_positions, quarterly_sums):
            ax2.axvline(x=pos, color='red', linestyle='--', alpha=0.7)
            ax2.text(pos, max(cumulative_revenue)*0.8, f'Q{quarter_positions.index(pos)+1}\n${q_sum/1000:.0f}K',
                    ha='center', va='center', fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.8))
        
        ax2.set_title('Revenue Sum Analysis with Quarterly Totals', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Cumulative Revenue ($)', fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        # Format y-axis to show values in thousands
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
        
        # 3. Market Share Sum Evolution (Middle Left)
        ax3 = fig.add_subplot(gs[1, 0])
        
        # Calculate market share evolution
        base_share = market_intel.get('market_share', 20)
        share_evolution = []
        cumulative_share_gain = 0
        
        for i in range(12):
            monthly_gain = base_share * (0.05 + i * 0.02)  # Increasing market penetration
            cumulative_share_gain += monthly_gain
            total_share = min(45, base_share + cumulative_share_gain/12)  # Cap at 45%
            share_evolution.append(total_share)
        
        # Create area chart for market share sum
        ax3.fill_between(range(12), share_evolution, alpha=0.6, color='purple')
        ax3.plot(range(12), share_evolution, 'o-', linewidth=2, markersize=5, color='indigo')
        
        # Add sum annotation
        total_share_gain = share_evolution[-1] - share_evolution[0]
        ax3.text(6, max(share_evolution)*0.8, f'Total Gain:\n+{total_share_gain:.1f}%',
                ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
        
        ax3.set_title('Market Share Sum Evolution', fontweight='bold')
        ax3.set_ylabel('Market Share (%)')
        ax3.set_xlabel('Months')
        ax3.set_xticks(range(0, 12, 2))
        ax3.set_xticklabels([months[i] for i in range(0, 12, 2)])
        ax3.grid(True, alpha=0.3)
        
        # 4. Cost-Benefit Sum Analysis (Middle Center)
        ax4 = fig.add_subplot(gs[1, 1])
        
        # Calculate costs and benefits
        categories = ['Marketing', 'Production', 'Logistics', 'Operations', 'R&D']
        monthly_costs = [50000, 120000, 30000, 40000, 25000]  # Base monthly costs
        monthly_benefits = [rev * 0.15 for rev in monthly_revenue[:5]]  # Benefits from first 5 months
        
        # Calculate cumulative sums
        cumulative_costs = np.cumsum(monthly_costs)
        cumulative_benefits = np.cumsum(monthly_benefits)
        
        # Create stacked bar chart
        x_pos = np.arange(len(categories))
        bars1 = ax4.bar(x_pos, cumulative_costs, alpha=0.7, color='red', label='Cumulative Costs')
        bars2 = ax4.bar(x_pos, cumulative_benefits, bottom=cumulative_costs, alpha=0.7, 
                       color='green', label='Cumulative Benefits')
        
        # Add sum labels
        for i, (cost, benefit) in enumerate(zip(cumulative_costs, cumulative_benefits)):
            total = cost + benefit
            ax4.text(i, total + max(cumulative_costs)*0.02, f'${total/1000:.0f}K',
                    ha='center', va='bottom', fontweight='bold')
        
        ax4.set_title('Cost-Benefit Sum Analysis', fontweight='bold')
        ax4.set_ylabel('Amount ($)')
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(categories, rotation=45)
        ax4.legend()
        ax4.grid(True, alpha=0.3, axis='y')
        
        # 5. Risk Factor Sum Assessment (Middle Right)
        ax5 = fig.add_subplot(gs[1, 2])
        
        # Risk factors with cumulative impact
        risk_factors = ['Political', 'Economic', 'Market', 'Operational', 'Financial']
        base_risks = [25, 30, 20, 15, 35]  # Base risk scores
        
        # Calculate cumulative risk exposure
        cumulative_risk = np.cumsum(base_risks)
        mitigation_effect = [5, 8, 12, 15, 20]  # Cumulative mitigation
        net_risk = [cum - mit for cum, mit in zip(cumulative_risk, mitigation_effect)]
        
        # Create waterfall-style chart
        ax5.bar(range(len(risk_factors)), base_risks, alpha=0.7, color='red', label='Individual Risk')
        ax5.plot(range(len(risk_factors)), cumulative_risk, 'ro-', linewidth=2, 
                markersize=6, label='Cumulative Risk')
        ax5.plot(range(len(risk_factors)), net_risk, 'go-', linewidth=2, 
                markersize=6, label='Net Risk (After Mitigation)')
        
        # Add sum annotation
        total_risk_reduction = cumulative_risk[-1] - net_risk[-1]
        ax5.text(2, max(cumulative_risk)*0.8, f'Total Risk\nReduction:\n-{total_risk_reduction}',
                ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        ax5.set_title('Risk Factor Sum Assessment', fontweight='bold')
        ax5.set_ylabel('Risk Score')
        ax5.set_xticks(range(len(risk_factors)))
        ax5.set_xticklabels(risk_factors, rotation=45)
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        
        # 6. Delivery Performance Sum (Middle Far Right)
        ax6 = fig.add_subplot(gs[1, 3])
        
        # Delivery metrics over time
        weeks = list(range(1, 13))  # 12 weeks
        weekly_deliveries = [predicted_demand // 12 + np.random.randint(-50, 50) for _ in weeks]
        weekly_deliveries = [max(50, d) for d in weekly_deliveries]  # Ensure positive values
        
        # Calculate cumulative deliveries
        cumulative_deliveries = np.cumsum(weekly_deliveries)
        
        # Create step plot for cumulative sum
        ax6.step(weeks, cumulative_deliveries, where='mid', linewidth=3, color='blue', alpha=0.8)
        ax6.fill_between(weeks, cumulative_deliveries, step='mid', alpha=0.3, color='blue')
        
        # Add milestone markers
        milestones = [cumulative_deliveries[2], cumulative_deliveries[5], 
                     cumulative_deliveries[8], cumulative_deliveries[11]]
        milestone_weeks = [3, 6, 9, 12]
        
        for week, milestone in zip(milestone_weeks, milestones):
            ax6.plot(week, milestone, 'ro', markersize=10)
            ax6.annotate(f'{milestone:,}', (week, milestone), xytext=(0, 15),
                        textcoords='offset points', ha='center', fontweight='bold')
        
        ax6.set_title('Delivery Performance Sum', fontweight='bold')
        ax6.set_ylabel('Cumulative Deliveries')
        ax6.set_xlabel('Weeks')
        ax6.grid(True, alpha=0.3)
        
        # 7. Comprehensive Summary Dashboard (Bottom - spans all columns)
        ax7 = fig.add_subplot(gs[2, :])
        
        # Create comprehensive summary with key sum metrics
        summary_metrics = {
            'Total Annual Demand': sum(monthly_demand),
            'Total Annual Revenue': sum(monthly_revenue),
            'Cumulative Market Share Gain': total_share_gain,
            'Total Risk Reduction': total_risk_reduction,
            'Total Deliveries (12 weeks)': cumulative_deliveries[-1],
            'Net Profit Projection': sum(monthly_revenue) * 0.15  # 15% profit margin
        }
        
        # Create horizontal bar chart for summary
        metrics_names = list(summary_metrics.keys())
        metrics_values = list(summary_metrics.values())
        
        # Normalize values for better visualization
        normalized_values = []
        for i, value in enumerate(metrics_values):
            if i in [0, 4]:  # Demand and deliveries
                normalized_values.append(value / 1000)  # Convert to thousands
            elif i in [1, 5]:  # Revenue and profit
                normalized_values.append(value / 1000000)  # Convert to millions
            else:
                normalized_values.append(value)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
        bars = ax7.barh(metrics_names, normalized_values, color=colors, alpha=0.8)
        
        # Add value labels
        for i, (bar, original_value) in enumerate(zip(bars, metrics_values)):
            if i in [0, 4]:  # Demand and deliveries
                label = f'{original_value:,.0f}'
            elif i in [1, 5]:  # Revenue and profit
                label = f'${original_value/1000000:.1f}M'
            else:
                label = f'{original_value:.1f}%' if i == 2 else f'{original_value:.0f}'
            
            ax7.text(bar.get_width() + max(normalized_values)*0.01, bar.get_y() + bar.get_height()/2,
                    label, va='center', fontweight='bold', fontsize=11)
        
        ax7.set_title('Comprehensive Sum Analysis Summary Dashboard', fontsize=16, fontweight='bold')
        ax7.set_xlabel('Normalized Values', fontweight='bold')
        ax7.grid(True, alpha=0.3, axis='x')
        
        # Add confidence indicator
        confidence_text = f'Analysis Confidence: {confidence*100:.1f}% | Market Growth: {market_growth:.1f}%'
        fig.text(0.02, 0.02, confidence_text, fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
        
        plt.tight_layout()
        
        # Save to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        print("Comprehensive sum graph generated successfully")
        return chart_b64
        
    except Exception as e:
        print(f"Sum graph generation error: {e}")
        return None

def generate_quarterly_sum_analysis(market_intel, predicted_demand, product, country, market_growth):
    """Generate quarterly sum analysis chart"""
    try:
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Quarterly Sum Analysis: {product} → {country}', fontsize=16, fontweight='bold')
        
        # 1. Quarterly Demand Sum (Top Left)
        quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024']
        quarterly_demand = []
        cumulative_demand = []
        total = 0
        
        for i in range(4):
            q_demand = predicted_demand * (1 + i * market_growth/400) * (1 + 0.1 * np.sin(i))
            q_demand = max(200, int(q_demand))
            quarterly_demand.append(q_demand)
            total += q_demand
            cumulative_demand.append(total)
        
        # Bar chart with cumulative line
        bars = ax1.bar(quarters, quarterly_demand, alpha=0.7, color='skyblue')
        ax1_twin = ax1.twinx()
        ax1_twin.plot(quarters, cumulative_demand, 'ro-', linewidth=3, markersize=8)
        
        # Add labels
        for bar, cum in zip(bars, cumulative_demand):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(quarterly_demand)*0.02,
                    f'{int(bar.get_height()):,}', ha='center', va='bottom', fontweight='bold')
        
        ax1.set_title('Quarterly Demand Sum', fontweight='bold')
        ax1.set_ylabel('Quarterly Demand', color='blue')
        ax1_twin.set_ylabel('Cumulative Sum', color='red')
        
        # 2. Revenue Sum by Product Category (Top Right)
        categories = ['Premium', 'Standard', 'Economy']
        category_percentages = [30, 50, 20]
        price_multipliers = [1.5, 1.0, 0.7]
        
        category_revenues = []
        for pct, mult in zip(category_percentages, price_multipliers):
            revenue = sum(quarterly_demand) * (pct/100) * mult * 150  # Base price $150
            category_revenues.append(revenue)
        
        # Pie chart with sum annotation
        wedges, texts, autotexts = ax2.pie(category_revenues, labels=categories, autopct='%1.1f%%',
                                          colors=['gold', 'lightcoral', 'lightgreen'])
        
        total_revenue = sum(category_revenues)
        ax2.text(0, -1.3, f'Total Revenue Sum: ${total_revenue/1000000:.1f}M', 
                ha='center', va='center', fontweight='bold', fontsize=12,
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))
        
        ax2.set_title('Revenue Sum by Category', fontweight='bold')
        
        # 3. Cost Accumulation Analysis (Bottom Left)
        cost_types = ['Production', 'Marketing', 'Logistics', 'Admin']
        monthly_costs = [80000, 25000, 15000, 10000]
        
        # Calculate quarterly cumulative costs
        quarterly_costs = [cost * 3 for cost in monthly_costs]  # 3 months per quarter
        cumulative_costs = np.cumsum(quarterly_costs)
        
        # Stacked bar chart
        bottom = 0
        colors = ['red', 'orange', 'yellow', 'green']
        for i, (cost_type, cost, color) in enumerate(zip(cost_types, quarterly_costs, colors)):
            ax3.bar('Q1-Q4 Sum', cost, bottom=bottom, label=cost_type, color=color, alpha=0.8)
            # Add cost label
            ax3.text(0, bottom + cost/2, f'${cost/1000:.0f}K', ha='center', va='center', fontweight='bold')
            bottom += cost
        
        # Add total sum label
        ax3.text(0, bottom + bottom*0.05, f'Total: ${bottom/1000:.0f}K', 
                ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        ax3.set_title('Quarterly Cost Sum Analysis', fontweight='bold')
        ax3.set_ylabel('Cost ($)')
        ax3.legend()
        
        # 4. Profit Margin Sum Evolution (Bottom Right)
        months = list(range(1, 13))
        monthly_profits = []
        cumulative_profit = []
        total_profit = 0
        
        for month in months:
            # Calculate monthly profit with growth
            monthly_revenue = predicted_demand * 150 * (1 + month * market_growth/1200)
            monthly_cost = sum(monthly_costs)
            profit = monthly_revenue - monthly_cost
            monthly_profits.append(profit)
            total_profit += profit
            cumulative_profit.append(total_profit)
        
        # Area chart for cumulative profit
        ax4.fill_between(months, cumulative_profit, alpha=0.6, color='green')
        ax4.plot(months, cumulative_profit, 'go-', linewidth=2, markersize=4)
        
        # Add milestone markers
        milestones = [3, 6, 9, 12]
        for milestone in milestones:
            profit_at_milestone = cumulative_profit[milestone-1]
            ax4.axvline(x=milestone, color='red', linestyle='--', alpha=0.7)
            ax4.text(milestone, profit_at_milestone, f'${profit_at_milestone/1000000:.1f}M',
                    ha='center', va='bottom', fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
        
        ax4.set_title('Cumulative Profit Sum Evolution', fontweight='bold')
        ax4.set_ylabel('Cumulative Profit ($)')
        ax4.set_xlabel('Months')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Quarterly sum analysis error: {e}")
        return None

def generate_market_penetration_sum_chart(market_intel, predicted_demand, product, country, confidence):
    """Generate market penetration sum analysis"""
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        fig.suptitle(f'Market Penetration Sum Analysis: {product} → {country}', 
                    fontsize=16, fontweight='bold')
        
        # 1. Regional Penetration Sum (Left)
        regions = ['North', 'South', 'East', 'West', 'Central']
        penetration_rates = [15, 12, 18, 10, 8]  # Initial penetration %
        
        # Calculate cumulative penetration over 12 months
        months = list(range(1, 13))
        cumulative_penetration = {region: [] for region in regions}
        
        for month in months:
            for i, region in enumerate(regions):
                # Growth rate varies by region
                growth_factor = 1 + (month * 0.02 * (1 + i * 0.1))
                current_penetration = min(45, penetration_rates[i] * growth_factor)
                
                if month == 1:
                    cumulative_penetration[region].append(current_penetration)
                else:
                    prev_total = cumulative_penetration[region][-1]
                    cumulative_penetration[region].append(prev_total + current_penetration * 0.1)
        
        # Plot cumulative penetration for each region
        colors = ['red', 'blue', 'green', 'orange', 'purple']
        for region, color in zip(regions, colors):
            ax1.plot(months, cumulative_penetration[region], 
                    marker='o', linewidth=2, label=region, color=color)
        
        # Add sum annotation
        total_penetration = sum([cumulative_penetration[region][-1] for region in regions])
        ax1.text(6, max([max(cumulative_penetration[region]) for region in regions]) * 0.8,
                f'Total Penetration Sum:\n{total_penetration:.1f}%',
                ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        ax1.set_title('Regional Market Penetration Sum', fontweight='bold')
        ax1.set_ylabel('Cumulative Penetration (%)')
        ax1.set_xlabel('Months')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Customer Acquisition Sum (Right)
        customer_segments = ['Enterprise', 'SMB', 'Individual']
        segment_weights = [40, 35, 25]  # Percentage of focus
        
        # Calculate monthly customer acquisition
        monthly_acquisitions = []
        cumulative_customers = []
        total_customers = 0
        
        for month in months:
            # Base acquisition rate with growth
            base_rate = predicted_demand * 0.1 * (1 + month * 0.05)
            monthly_acquisitions.append(int(base_rate))
            total_customers += int(base_rate)
            cumulative_customers.append(total_customers)
        
        # Create stacked area chart
        enterprise_customers = [int(acq * 0.4) for acq in monthly_acquisitions]
        smb_customers = [int(acq * 0.35) for acq in monthly_acquisitions]
        individual_customers = [int(acq * 0.25) for acq in monthly_acquisitions]
        
        # Calculate cumulative for each segment
        cum_enterprise = np.cumsum(enterprise_customers)
        cum_smb = np.cumsum(smb_customers)
        cum_individual = np.cumsum(individual_customers)
        
        ax2.fill_between(months, cum_enterprise, alpha=0.7, color='gold', label='Enterprise')
        ax2.fill_between(months, cum_enterprise, cum_enterprise + cum_smb, 
                        alpha=0.7, color='lightcoral', label='SMB')
        ax2.fill_between(months, cum_enterprise + cum_smb, 
                        cum_enterprise + cum_smb + cum_individual,
                        alpha=0.7, color='lightgreen', label='Individual')
        
        # Add total sum line
        ax2.plot(months, cumulative_customers, 'ko-', linewidth=3, markersize=6, label='Total Sum')
        
        # Add final sum annotation
        ax2.text(9, cumulative_customers[-1] * 0.8, 
                f'Total Customers:\n{cumulative_customers[-1]:,}',
                ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))
        
        ax2.set_title('Customer Acquisition Sum by Segment', fontweight='bold')
        ax2.set_ylabel('Cumulative Customers')
        ax2.set_xlabel('Months')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_b64
        
    except Exception as e:
        print(f"Market penetration sum chart error: {e}")
        return None

# Export the main functions
__all__ = [
    'generate_comprehensive_sum_graph',
    'generate_quarterly_sum_analysis', 
    'generate_market_penetration_sum_chart'
]