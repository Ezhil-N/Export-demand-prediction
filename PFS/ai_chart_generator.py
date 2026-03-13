"""
AI-Powered Chart Generator for Market Intelligence Reports
Generates sophisticated charts based on market intelligence data using AI insights
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import base64
from io import BytesIO
import warnings
warnings.filterwarnings('ignore')

# Set style for professional charts
plt.style.use('default')
sns.set_palette("husl")

class AIChartGenerator:
    """AI-powered chart generator for market intelligence reports"""
    
    def __init__(self):
        self.colors = {
            'primary': '#2563eb',
            'success': '#10b981', 
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'info': '#06b6d4',
            'purple': '#8b5cf6',
            'gray': '#6b7280'
        }
        
        # Enhanced color palettes for different chart types
        self.palettes = {
            'market_analysis': ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'],
            'financial': ['#059669', '#dc2626', '#7c3aed', '#0891b2'],
            'risk_assessment': ['#ef4444', '#f59e0b', '#10b981'],
            'competitive': ['#2563eb', '#ef4444', '#f59e0b', '#10b981', '#8b5cf6', '#6b7280']
        }
        
        # Market intelligence context for smarter chart generation
        self.market_contexts = {
            'high_growth': {'threshold': 15, 'emphasis': 'opportunity'},
            'stable_market': {'threshold': 8, 'emphasis': 'efficiency'},
            'declining_market': {'threshold': 3, 'emphasis': 'risk_mitigation'}
        }
        
    def generate_market_intelligence_dashboard(self, market_intel, product, country, predicted_demand, delivery_days, confidence):
        """Generate comprehensive AI Market Intelligence Dashboard with contextual intelligence"""
        try:
            # Analyze market context for intelligent chart selection
            market_context = self._analyze_market_context(market_intel, predicted_demand, confidence)
            
            # Create figure with adaptive layout based on context
            fig = plt.figure(figsize=(20, 14))
            gs = fig.add_gridspec(4, 4, hspace=0.4, wspace=0.3)
            
            # Dynamic title with market intelligence insights
            growth_rate = market_intel.get('growth_potential', 12)
            risk_level = market_intel.get('risk_level', 'Medium')
            title_suffix = f"Growth: {growth_rate:.1f}% | Risk: {risk_level} | Confidence: {confidence*100:.0f}%"
            
            fig.suptitle(f'AI Market Intelligence Dashboard\n{product} → {country}\n{title_suffix}', 
                        fontsize=18, fontweight='bold', y=0.96)
            
            # Intelligent chart selection based on market context
            if market_context['emphasis'] == 'opportunity':
                # High-growth market: emphasize opportunity and expansion
                ax1 = fig.add_subplot(gs[0, 0])
                self._create_enhanced_opportunity_matrix(ax1, market_intel, predicted_demand, confidence, market_context)
                
                ax2 = fig.add_subplot(gs[0, 1])
                self._create_growth_acceleration_chart(ax2, market_intel, predicted_demand)
                
            elif market_context['emphasis'] == 'risk_mitigation':
                # Declining market: emphasize risk management
                ax1 = fig.add_subplot(gs[0, 0])
                self._create_risk_mitigation_matrix(ax1, market_intel, predicted_demand, confidence)
                
                ax2 = fig.add_subplot(gs[0, 1])
                self._create_defensive_strategy_chart(ax2, market_intel, predicted_demand)
                
            else:
                # Stable market: balanced approach
                ax1 = fig.add_subplot(gs[0, 0])
                self._create_opportunity_matrix(ax1, market_intel, predicted_demand, confidence)
                
                ax2 = fig.add_subplot(gs[0, 1])
                self._create_market_growth_chart(ax2, market_intel, predicted_demand)
            
            # 3. Adaptive Risk Assessment
            ax3 = fig.add_subplot(gs[0, 2], projection='polar')
            self._create_contextual_risk_radar(ax3, market_intel, delivery_days, confidence, market_context)
            
            # 4. Intelligent Competitive Analysis
            ax4 = fig.add_subplot(gs[0, 3])
            self._create_smart_competitive_landscape(ax4, market_intel, predicted_demand, market_context)
            
            # 5. Revenue Projection Timeline (Second Row - Spans 2 columns)
            ax5 = fig.add_subplot(gs[1, :2])
            self._create_revenue_projection(ax5, market_intel, predicted_demand, product)
            
            # 6. Supply Chain Efficiency (Second Row - Right 2 columns)
            ax6 = fig.add_subplot(gs[1, 2:])
            self._create_supply_chain_analysis(ax6, market_intel, delivery_days, country)
            
            # 7. Market Penetration Strategy (Third Row - Left 2 columns)
            ax7 = fig.add_subplot(gs[2, :2])
            self._create_penetration_strategy(ax7, market_intel, predicted_demand, confidence)
            
            # 8. Price Optimization Analysis (Third Row - Right 2 columns)
            ax8 = fig.add_subplot(gs[2, 2:])
            self._create_price_optimization(ax8, market_intel, product, country)
            
            # 9. AI Insights Summary (Bottom Row - Spans all columns)
            ax9 = fig.add_subplot(gs[3, :])
            self._create_insights_summary(ax9, market_intel, product, country)
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
            buffer.seek(0)
            chart_b64 = base64.b64encode(buffer.getvalue()).decode()
            plt.close()
            
            return chart_b64
            
        except Exception as e:
            print(f"AI Dashboard generation error: {e}")
            return self._create_fallback_chart(product, country, "AI Market Intelligence Dashboard")
    
    def _create_opportunity_matrix(self, ax, market_intel, predicted_demand, confidence):
        """Create market opportunity matrix"""
        try:
            # Calculate opportunity scores
            market_size_score = min(100, (market_intel.get('market_size', 5000) / 100))
            growth_score = market_intel.get('growth_potential', 12) * 4
            risk_score = 100 - market_intel.get('risk_score', 30)
            confidence_score = confidence * 100
            
            # Plot opportunity bubble
            opportunity = (market_size_score + growth_score) / 2
            readiness = (risk_score + confidence_score) / 2
            
            # Create quadrants
            ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
            ax.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
            
            # Plot main opportunity point
            size = predicted_demand / 10
            ax.scatter([opportunity], [readiness], s=size, c=self.colors['success'], 
                      alpha=0.7, edgecolors='black', linewidth=2)
            
            # Add quadrant labels
            ax.text(25, 75, 'High Readiness\nLow Opportunity', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
            ax.text(75, 75, 'High Readiness\nHigh Opportunity', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))
            ax.text(25, 25, 'Low Readiness\nLow Opportunity', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
            ax.text(75, 25, 'Low Readiness\nHigh Opportunity', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
            
            ax.set_xlim(0, 100)
            ax.set_ylim(0, 100)
            ax.set_xlabel('Market Opportunity Score')
            ax.set_ylabel('Market Readiness Score')
            ax.set_title('AI Opportunity Matrix', fontweight='bold')
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Opportunity Matrix\nData Processing...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_market_growth_chart(self, ax, market_intel, predicted_demand):
        """Create market growth projection chart"""
        try:
            quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024', 'Q1 2025', 'Q2 2025']
            growth_rate = market_intel.get('growth_potential', 12) / 100
            
            # Generate growth projection
            base_market = market_intel.get('market_size', predicted_demand * 10)
            projections = []
            for i, quarter in enumerate(quarters):
                seasonal_factor = 1.1 if 'Q4' in quarter or 'Q1' in quarter else 1.0
                growth_factor = (1 + growth_rate) ** (i / 4)
                projection = base_market * growth_factor * seasonal_factor
                projections.append(projection)
            
            # Create bar chart with gradient effect
            bars = ax.bar(range(len(quarters)), projections, 
                         color=[self.colors['primary'] if i < 4 else self.colors['success'] 
                               for i in range(len(quarters))], alpha=0.8)
            
            # Add trend line
            z = np.polyfit(range(len(quarters)), projections, 1)
            trend_line = np.poly1d(z)
            ax.plot(range(len(quarters)), trend_line(range(len(quarters))), 
                   '--', color=self.colors['danger'], linewidth=2, label='Growth Trend')
            
            # Add value labels
            for i, (bar, value) in enumerate(zip(bars, projections)):
                ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + max(projections)*0.01,
                       f'{value/1000:.1f}K', ha='center', va='bottom', fontweight='bold')
            
            ax.set_xticks(range(len(quarters)))
            ax.set_xticklabels(quarters, rotation=45)
            ax.set_title('Market Growth Projection', fontweight='bold')
            ax.set_ylabel('Market Size (Units)')
            ax.legend()
            ax.grid(True, alpha=0.3, axis='y')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Market Growth\nProjection Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_risk_radar(self, ax, market_intel, delivery_days, confidence):
        """Create risk assessment radar chart"""
        try:
            # Risk categories
            categories = ['Political\nRisk', 'Economic\nRisk', 'Market\nRisk', 
                         'Operational\nRisk', 'Logistics\nRisk', 'Currency\nRisk']
            
            # Calculate risk scores (lower is better)
            base_risk = market_intel.get('risk_score', 30)
            risk_scores = [
                base_risk * 0.8,  # Political
                base_risk * 1.1,  # Economic
                (1 - confidence) * 80,  # Market
                base_risk * 0.9,  # Operational
                min(80, delivery_days * 2),  # Logistics
                base_risk * 1.2   # Currency
            ]
            
            # Prepare data for radar chart
            angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
            risk_scores += risk_scores[:1]  # Complete the circle
            angles += angles[:1]
            
            # Plot radar chart
            ax.plot(angles, risk_scores, 'o-', linewidth=2, color=self.colors['danger'], label='Current Risk')
            ax.fill(angles, risk_scores, alpha=0.25, color=self.colors['danger'])
            
            # Add mitigation potential
            mitigation_scores = [max(20, score * 0.6) for score in risk_scores[:-1]] + [max(20, risk_scores[0] * 0.6)]
            ax.plot(angles, mitigation_scores, 'o-', linewidth=2, color=self.colors['success'], label='Post-Mitigation')
            ax.fill(angles, mitigation_scores, alpha=0.15, color=self.colors['success'])
            
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories)
            ax.set_ylim(0, 100)
            ax.set_title('Risk Assessment Radar', fontweight='bold', pad=20)
            ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
            ax.grid(True)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Risk Assessment\nRadar Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_competitive_landscape(self, ax, market_intel, predicted_demand):
        """Create competitive landscape analysis"""
        try:
            competition_level = market_intel.get('competition_level', 'Medium')
            market_share = market_intel.get('market_share', 25)
            
            # Define competitive scenario based on competition level
            if competition_level == 'High':
                competitors = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B', 'Others']
                shares = [market_share, 35, 20, 15, 30-market_share]
                colors = [self.colors['success'], self.colors['danger'], self.colors['warning'], 
                         self.colors['info'], self.colors['gray']]
            elif competition_level == 'Low':
                competitors = ['Your Product', 'Competitor A', 'Competitor B', 'Others']
                shares = [market_share, 25, 20, 55-market_share]
                colors = [self.colors['success'], self.colors['warning'], self.colors['info'], self.colors['gray']]
            else:  # Medium
                competitors = ['Your Product', 'Market Leader', 'Competitor A', 'Others']
                shares = [market_share, 30, 25, 45-market_share]
                colors = [self.colors['success'], self.colors['danger'], self.colors['warning'], self.colors['gray']]
            
            # Create pie chart
            wedges, texts, autotexts = ax.pie(shares, labels=competitors, autopct='%1.1f%%',
                                             colors=colors, startangle=90, explode=[0.1, 0, 0, 0] + ([0] if len(shares) > 4 else []))
            
            # Enhance text
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title(f'Competitive Landscape\n({competition_level} Competition)', fontweight='bold')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Competitive\nLandscape Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_revenue_projection(self, ax, market_intel, predicted_demand, product):
        """Create revenue projection timeline"""
        try:
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            
            # Get price range
            price_range = market_intel.get('optimal_price_range', {'min': 100, 'max': 200})
            avg_price = (price_range['min'] + price_range['max']) / 2
            
            # Generate revenue projections
            growth_rate = market_intel.get('growth_potential', 12) / 100
            seasonal_peaks = market_intel.get('seasonal_peak', 'Q4')
            
            revenues = []
            demands = []
            for i, month in enumerate(months):
                # Seasonal adjustment
                if seasonal_peaks == 'Q4' and i >= 9:  # Oct, Nov, Dec
                    seasonal_mult = 1.3
                elif seasonal_peaks == 'Q1' and i <= 2:  # Jan, Feb, Mar
                    seasonal_mult = 1.2
                elif seasonal_peaks == 'Q2' and 3 <= i <= 5:  # Apr, May, Jun
                    seasonal_mult = 1.15
                elif seasonal_peaks == 'Q3' and 6 <= i <= 8:  # Jul, Aug, Sep
                    seasonal_mult = 1.25
                else:
                    seasonal_mult = 1.0
                
                # Growth factor
                growth_mult = (1 + growth_rate) ** (i / 12)
                
                # Calculate demand and revenue
                monthly_demand = predicted_demand * growth_mult * seasonal_mult
                monthly_revenue = monthly_demand * avg_price
                
                demands.append(monthly_demand)
                revenues.append(monthly_revenue)
            
            # Create dual-axis chart
            ax2 = ax.twinx()
            
            # Plot revenue bars
            bars = ax.bar(months, revenues, alpha=0.7, color=self.colors['success'], label='Revenue')
            
            # Plot demand line
            line = ax2.plot(months, demands, marker='o', linewidth=3, color=self.colors['primary'], 
                           markersize=6, label='Demand')
            
            # Formatting
            ax.set_title('Revenue & Demand Projection Timeline', fontweight='bold', fontsize=14)
            ax.set_ylabel('Revenue ($)', color=self.colors['success'], fontweight='bold')
            ax2.set_ylabel('Demand (Units)', color=self.colors['primary'], fontweight='bold')
            ax.tick_params(axis='x', rotation=45)
            
            # Add legends
            ax.legend(loc='upper left')
            ax2.legend(loc='upper right')
            
            # Add grid
            ax.grid(True, alpha=0.3, axis='y')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Revenue Projection\nTimeline Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_supply_chain_analysis(self, ax, market_intel, delivery_days, country):
        """Create supply chain efficiency analysis"""
        try:
            # Supply chain stages
            stages = ['Sourcing', 'Production', 'Quality\nControl', 'Packaging', 'Shipping', 'Customs', 'Delivery']
            
            # Calculate efficiency scores based on delivery days and country
            base_efficiency = market_intel.get('logistics_efficiency', 85)
            
            # Stage-specific efficiency calculations
            efficiencies = []
            for i, stage in enumerate(stages):
                if 'Shipping' in stage or 'Delivery' in stage:
                    # Shipping and delivery affected by delivery days
                    efficiency = max(60, base_efficiency - (delivery_days - 15) * 2)
                elif 'Customs' in stage:
                    # Customs efficiency varies by country
                    country_factors = {'USA': 90, 'Germany': 95, 'UK': 88, 'China': 75, 'India': 70}
                    efficiency = country_factors.get(country, 80)
                else:
                    # Other stages have base efficiency with some variation
                    efficiency = base_efficiency + np.random.uniform(-5, 5)
                
                efficiencies.append(max(60, min(100, efficiency)))
            
            # Create horizontal bar chart
            bars = ax.barh(stages, efficiencies, 
                          color=[self.colors['success'] if e >= 85 else 
                                self.colors['warning'] if e >= 75 else 
                                self.colors['danger'] for e in efficiencies])
            
            # Add efficiency labels
            for bar, efficiency in zip(bars, efficiencies):
                ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                       f'{efficiency:.0f}%', va='center', fontweight='bold')
            
            # Add target line
            ax.axvline(x=85, color='red', linestyle='--', alpha=0.7, label='Target (85%)')
            
            ax.set_xlim(0, 100)
            ax.set_xlabel('Efficiency Score (%)')
            ax.set_title('Supply Chain Efficiency Analysis', fontweight='bold')
            ax.legend()
            ax.grid(True, alpha=0.3, axis='x')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Supply Chain\nAnalysis Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_penetration_strategy(self, ax, market_intel, predicted_demand, confidence):
        """Create market penetration strategy visualization"""
        try:
            # Penetration phases
            phases = ['Market\nEntry', 'Initial\nGrowth', 'Expansion', 'Market\nLeader', 'Dominance']
            
            # Calculate progression based on market intelligence
            market_size = market_intel.get('market_size', 5000)
            competition = market_intel.get('competition_level', 'Medium')
            
            # Phase progression scores
            current_phase = 0  # Starting phase
            if predicted_demand > 500:
                current_phase = 1
            if predicted_demand > 1000 and confidence > 0.8:
                current_phase = 2
            if market_intel.get('market_share', 20) > 25:
                current_phase = 3
            if market_intel.get('market_share', 20) > 40:
                current_phase = 4
            
            # Create phase progression chart
            phase_scores = []
            for i in range(len(phases)):
                if i <= current_phase:
                    score = 100 - (i * 5)  # Decreasing confidence for future phases
                elif i == current_phase + 1:
                    score = 70  # Next achievable phase
                else:
                    score = 30  # Future phases
                phase_scores.append(score)
            
            # Create stacked bar chart showing progression
            colors = [self.colors['success'] if i <= current_phase else 
                     self.colors['warning'] if i == current_phase + 1 else 
                     self.colors['gray'] for i in range(len(phases))]
            
            bars = ax.bar(phases, phase_scores, color=colors, alpha=0.8)
            
            # Add current phase indicator
            if current_phase < len(phases):
                ax.annotate('Current Phase', 
                           xy=(current_phase, phase_scores[current_phase]), 
                           xytext=(10, 20), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
                           arrowprops=dict(arrowstyle='->', color='black'))
            
            # Add score labels
            for bar, score in zip(bars, phase_scores):
                ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 2,
                       f'{score:.0f}%', ha='center', va='bottom', fontweight='bold')
            
            ax.set_ylim(0, 110)
            ax.set_ylabel('Readiness Score (%)')
            ax.set_title('Market Penetration Strategy Roadmap', fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Penetration Strategy\nRoadmap Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_price_optimization(self, ax, market_intel, product, country):
        """Create price optimization analysis"""
        try:
            price_range = market_intel.get('optimal_price_range', {'min': 100, 'max': 200})
            
            # Price points for analysis
            prices = np.linspace(price_range['min'] * 0.8, price_range['max'] * 1.2, 20)
            
            # Calculate demand elasticity (simplified model)
            optimal_price = (price_range['min'] + price_range['max']) / 2
            max_demand = 1000  # Baseline demand
            
            demands = []
            revenues = []
            profits = []
            
            for price in prices:
                # Price elasticity calculation
                price_ratio = price / optimal_price
                if price_ratio > 1:
                    # Higher price reduces demand
                    demand = max_demand * (2 - price_ratio) ** 2
                else:
                    # Lower price increases demand
                    demand = max_demand * (1 + (1 - price_ratio) * 0.5)
                
                demand = max(50, demand)  # Minimum demand
                revenue = price * demand
                
                # Simplified profit calculation (assuming 60% cost ratio)
                cost_per_unit = optimal_price * 0.6
                profit = (price - cost_per_unit) * demand
                
                demands.append(demand)
                revenues.append(revenue)
                profits.append(max(0, profit))
            
            # Plot multiple lines
            ax2 = ax.twinx()
            
            line1 = ax.plot(prices, demands, label='Demand', color=self.colors['primary'], linewidth=2)
            line2 = ax2.plot(prices, revenues, label='Revenue', color=self.colors['success'], linewidth=2)
            line3 = ax2.plot(prices, profits, label='Profit', color=self.colors['warning'], linewidth=2)
            
            # Mark optimal points
            max_revenue_idx = np.argmax(revenues)
            max_profit_idx = np.argmax(profits)
            
            ax2.scatter([prices[max_revenue_idx]], [revenues[max_revenue_idx]], 
                       color=self.colors['success'], s=100, zorder=5, label='Max Revenue')
            ax2.scatter([prices[max_profit_idx]], [profits[max_profit_idx]], 
                       color=self.colors['warning'], s=100, zorder=5, label='Max Profit')
            
            # Formatting
            ax.set_xlabel('Price ($)')
            ax.set_ylabel('Demand (Units)', color=self.colors['primary'])
            ax2.set_ylabel('Revenue/Profit ($)', color=self.colors['success'])
            ax.set_title('Price Optimization Analysis', fontweight='bold')
            
            # Combine legends
            lines1, labels1 = ax.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
            
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Price Optimization\nAnalysis Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_insights_summary(self, ax, market_intel, product, country):
        """Create AI insights summary visualization"""
        try:
            insights = market_intel.get('insights', [])[:6]  # Top 6 insights
            
            if not insights:
                insights = [
                    f"🚀 Strong market opportunity for {product} in {country}",
                    f"📈 Growth potential: {market_intel.get('growth_potential', 12):.1f}%",
                    f"🎯 Target market share: {market_intel.get('market_share', 25):.1f}%",
                    f"⚡ Competitive advantage through quality and service",
                    f"🌍 Regional expansion opportunities identified",
                    f"💰 Optimal pricing strategy recommended"
                ]
            
            # Remove axis
            ax.axis('off')
            
            # Create insight boxes
            box_height = 0.12
            box_width = 0.45
            start_y = 0.85
            
            for i, insight in enumerate(insights):
                # Determine position (2 columns)
                col = i % 2
                row = i // 2
                
                x = 0.02 + col * 0.5
                y = start_y - row * (box_height + 0.05)
                
                # Create colored box
                colors = [self.colors['success'], self.colors['info'], self.colors['warning'], 
                         self.colors['purple'], self.colors['primary'], self.colors['danger']]
                box_color = colors[i % len(colors)]
                
                # Add rectangle
                rect = patches.Rectangle((x, y), box_width, box_height, 
                                       linewidth=2, edgecolor=box_color, 
                                       facecolor=box_color, alpha=0.1)
                ax.add_patch(rect)
                
                # Add text
                clean_insight = insight.replace('🚀', '').replace('📈', '').replace('🎯', '').replace('⚡', '').replace('🌍', '').replace('💰', '').strip()
                ax.text(x + 0.01, y + box_height/2, clean_insight, 
                       fontsize=10, fontweight='bold', va='center', ha='left',
                       wrap=True, color='black')
            
            # Add title
            ax.text(0.5, 0.95, 'AI Market Intelligence Insights Summary', 
                   ha='center', va='center', fontsize=16, fontweight='bold',
                   transform=ax.transAxes)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'AI Insights Summary\nLoading...', 
                   ha='center', va='center', transform=ax.transAxes, fontsize=14)
    
    def _analyze_market_context(self, market_intel, predicted_demand, confidence):
        """Analyze market context to determine optimal chart emphasis"""
        try:
            growth_rate = market_intel.get('growth_potential', 12)
            risk_score = market_intel.get('risk_score', 30)
            market_size = market_intel.get('market_size', 5000)
            competition_level = market_intel.get('competition_level', 'Medium')
            
            # Determine market context
            if growth_rate >= 15 and risk_score < 40 and confidence > 0.8:
                context_type = 'high_opportunity'
                emphasis = 'opportunity'
            elif growth_rate < 5 or risk_score > 60 or confidence < 0.6:
                context_type = 'high_risk'
                emphasis = 'risk_mitigation'
            else:
                context_type = 'balanced'
                emphasis = 'efficiency'
            
            return {
                'type': context_type,
                'emphasis': emphasis,
                'growth_rate': growth_rate,
                'risk_score': risk_score,
                'market_size': market_size,
                'competition_level': competition_level,
                'confidence': confidence,
                'predicted_demand': predicted_demand
            }
        except Exception as e:
            print(f"Market context analysis error: {e}")
            return {'type': 'balanced', 'emphasis': 'efficiency'}
    
    def _create_enhanced_opportunity_matrix(self, ax, market_intel, predicted_demand, confidence, market_context):
        """Create enhanced opportunity matrix for high-growth markets"""
        try:
            # Enhanced opportunity scoring for high-growth contexts
            market_size_score = min(100, (market_intel.get('market_size', 5000) / 100))
            growth_score = market_intel.get('growth_potential', 12) * 5  # Amplified for high-growth
            risk_score = 100 - market_intel.get('risk_score', 30)
            confidence_score = confidence * 100
            
            # Calculate enhanced opportunity metrics
            opportunity = (market_size_score + growth_score * 1.5) / 2.5
            readiness = (risk_score + confidence_score * 1.2) / 2.2
            
            # Create dynamic quadrants with growth emphasis
            ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
            ax.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
            
            # Plot opportunity with size based on market potential
            size = (predicted_demand / 5) + (market_context['growth_rate'] * 10)
            ax.scatter([opportunity], [readiness], s=size, c=self.colors['success'], 
                      alpha=0.8, edgecolors='darkgreen', linewidth=3)
            
            # Enhanced quadrant labels for growth context
            ax.text(25, 75, 'Scale Ready\nModerate Growth', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
            ax.text(75, 75, 'EXPANSION ZONE\nHigh Growth Potential', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8), fontweight='bold')
            ax.text(25, 25, 'Market Research\nNeeded', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
            ax.text(75, 25, 'High Risk\nHigh Reward', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='orange', alpha=0.8))
            
            # Add growth trajectory arrow
            if opportunity > 60 and readiness > 60:
                ax.annotate('Growth Trajectory', xy=(opportunity, readiness), 
                           xytext=(opportunity-15, readiness-15),
                           arrowprops=dict(arrowstyle='->', color='green', lw=3),
                           fontsize=12, fontweight='bold', color='green')
            
            ax.set_xlim(0, 100)
            ax.set_ylim(0, 100)
            ax.set_xlabel('Market Opportunity Score', fontweight='bold')
            ax.set_ylabel('Market Readiness Score', fontweight='bold')
            ax.set_title('Enhanced Opportunity Matrix\n(Growth-Optimized)', fontweight='bold')
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Enhanced Opportunity\nMatrix Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_risk_mitigation_matrix(self, ax, market_intel, predicted_demand, confidence):
        """Create risk-focused matrix for challenging markets"""
        try:
            # Risk-focused scoring
            risk_score = market_intel.get('risk_score', 30)
            mitigation_potential = 100 - risk_score * 0.6  # Mitigation capability
            market_stability = confidence * 80 + 20  # Market stability score
            
            # Plot risk vs mitigation
            ax.scatter([risk_score], [mitigation_potential], s=300, c=self.colors['warning'], 
                      alpha=0.8, edgecolors='red', linewidth=2)
            
            # Risk quadrants
            ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
            ax.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
            
            # Risk-focused quadrant labels
            ax.text(25, 75, 'LOW RISK\nHigh Mitigation', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8), fontweight='bold')
            ax.text(75, 75, 'MANAGEABLE\nHigh Risk/High Mitigation', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.8))
            ax.text(25, 25, 'STABLE\nLow Risk/Low Mitigation', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
            ax.text(75, 25, 'DANGER ZONE\nHigh Risk/Low Mitigation', ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.8), fontweight='bold')
            
            ax.set_xlim(0, 100)
            ax.set_ylim(0, 100)
            ax.set_xlabel('Risk Level', fontweight='bold')
            ax.set_ylabel('Mitigation Potential', fontweight='bold')
            ax.set_title('Risk Mitigation Matrix\n(Defense-Optimized)', fontweight='bold')
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Risk Mitigation\nMatrix Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_growth_acceleration_chart(self, ax, market_intel, predicted_demand):
        """Create growth acceleration chart for high-opportunity markets"""
        try:
            quarters = ['Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024', 'Q1 2025', 'Q2 2025']
            growth_rate = market_intel.get('growth_potential', 12) / 100
            
            # Accelerated growth projections
            base_market = market_intel.get('market_size', predicted_demand * 10)
            conservative = []
            aggressive = []
            optimal = []
            
            for i, quarter in enumerate(quarters):
                # Conservative growth
                conservative_growth = base_market * (1 + growth_rate * 0.7) ** (i / 4)
                conservative.append(conservative_growth)
                
                # Aggressive growth (with market expansion)
                aggressive_growth = base_market * (1 + growth_rate * 1.5) ** (i / 4)
                aggressive.append(aggressive_growth)
                
                # Optimal growth (balanced)
                optimal_growth = base_market * (1 + growth_rate * 1.1) ** (i / 4)
                optimal.append(optimal_growth)
            
            # Plot multiple growth scenarios
            ax.plot(quarters, conservative, marker='s', linewidth=2, color=self.colors['info'], 
                   label='Conservative', alpha=0.8)
            ax.plot(quarters, optimal, marker='o', linewidth=3, color=self.colors['success'], 
                   label='Optimal Strategy', alpha=0.9)
            ax.plot(quarters, aggressive, marker='^', linewidth=2, color=self.colors['warning'], 
                   label='Aggressive Expansion', alpha=0.8)
            
            # Fill area between conservative and aggressive
            ax.fill_between(quarters, conservative, aggressive, alpha=0.2, color=self.colors['primary'])
            
            ax.set_title('Growth Acceleration Scenarios', fontweight='bold')
            ax.set_ylabel('Market Size (Units)', fontweight='bold')
            ax.legend(loc='upper left')
            ax.grid(True, alpha=0.3)
            ax.tick_params(axis='x', rotation=45)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Growth Acceleration\nChart Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_defensive_strategy_chart(self, ax, market_intel, predicted_demand):
        """Create defensive strategy chart for high-risk markets"""
        try:
            strategies = ['Market\nDefense', 'Cost\nOptimization', 'Quality\nFocus', 
                         'Niche\nPositioning', 'Partnership\nStrategy']
            
            # Defensive strategy effectiveness scores
            risk_score = market_intel.get('risk_score', 30)
            effectiveness = [
                max(60, 90 - risk_score * 0.5),  # Market Defense
                85,  # Cost Optimization (always effective)
                max(70, 95 - risk_score * 0.3),  # Quality Focus
                max(50, 80 - risk_score * 0.4),  # Niche Positioning
                max(65, 88 - risk_score * 0.2)   # Partnership Strategy
            ]
            
            # Implementation difficulty
            difficulty = [70, 40, 60, 50, 75]
            
            # Create bubble chart
            colors = [self.colors['danger'], self.colors['success'], self.colors['primary'], 
                     self.colors['warning'], self.colors['purple']]
            
            for i, (strategy, eff, diff, color) in enumerate(zip(strategies, effectiveness, difficulty, colors)):
                ax.scatter([diff], [eff], s=300, c=color, alpha=0.7, edgecolors='black')
                ax.annotate(strategy, (diff, eff), xytext=(5, 5), textcoords='offset points',
                           fontsize=9, fontweight='bold')
            
            # Add strategy zones
            ax.axhline(y=70, color='gray', linestyle='--', alpha=0.5, label='Effectiveness Threshold')
            ax.axvline(x=60, color='gray', linestyle='--', alpha=0.5, label='Difficulty Threshold')
            
            ax.set_xlim(30, 90)
            ax.set_ylim(40, 100)
            ax.set_xlabel('Implementation Difficulty', fontweight='bold')
            ax.set_ylabel('Strategy Effectiveness', fontweight='bold')
            ax.set_title('Defensive Strategy Matrix', fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Defensive Strategy\nChart Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_contextual_risk_radar(self, ax, market_intel, delivery_days, confidence, market_context):
        """Create contextual risk radar based on market emphasis"""
        try:
            if market_context['emphasis'] == 'opportunity':
                # Growth-focused risk categories
                categories = ['Scaling\nRisk', 'Competition\nRisk', 'Resource\nRisk', 
                             'Market\nSaturation', 'Execution\nRisk', 'Technology\nRisk']
            elif market_context['emphasis'] == 'risk_mitigation':
                # Defense-focused risk categories
                categories = ['Financial\nRisk', 'Market\nDecline', 'Competitive\nPressure', 
                             'Operational\nRisk', 'Regulatory\nRisk', 'Reputation\nRisk']
            else:
                # Balanced risk categories
                categories = ['Political\nRisk', 'Economic\nRisk', 'Market\nRisk', 
                             'Operational\nRisk', 'Logistics\nRisk', 'Currency\nRisk']
            
            # Calculate contextual risk scores
            base_risk = market_intel.get('risk_score', 30)
            risk_scores = []
            
            for i, category in enumerate(categories):
                if market_context['emphasis'] == 'opportunity':
                    # Lower base risk for growth scenarios
                    risk = base_risk * 0.8 * (1 + i * 0.1)
                elif market_context['emphasis'] == 'risk_mitigation':
                    # Higher risk awareness for defensive scenarios
                    risk = base_risk * 1.2 * (1 + i * 0.05)
                else:
                    # Balanced risk assessment
                    risk = base_risk * (0.9 + i * 0.1)
                
                risk_scores.append(min(100, max(10, risk)))
            
            # Prepare radar chart data
            angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
            risk_scores += risk_scores[:1]
            angles += angles[:1]
            
            # Plot contextual radar
            color = self.colors['danger'] if market_context['emphasis'] == 'risk_mitigation' else self.colors['warning']
            ax.plot(angles, risk_scores, 'o-', linewidth=2, color=color, label='Current Risk')
            ax.fill(angles, risk_scores, alpha=0.25, color=color)
            
            # Add mitigation potential if relevant
            if market_context['emphasis'] != 'opportunity':
                mitigation_scores = [max(15, score * 0.6) for score in risk_scores[:-1]] + [max(15, risk_scores[0] * 0.6)]
                ax.plot(angles, mitigation_scores, 'o-', linewidth=2, color=self.colors['success'], label='Post-Mitigation')
                ax.fill(angles, mitigation_scores, alpha=0.15, color=self.colors['success'])
            
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories)
            ax.set_ylim(0, 100)
            ax.set_title(f'Contextual Risk Assessment\n({market_context["emphasis"].replace("_", " ").title()})', 
                        fontweight='bold', pad=20)
            ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
            ax.grid(True)
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Contextual Risk\nRadar Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_smart_competitive_landscape(self, ax, market_intel, predicted_demand, market_context):
        """Create intelligent competitive landscape based on market context"""
        try:
            competition_level = market_intel.get('competition_level', 'Medium')
            market_share = market_intel.get('market_share', 25)
            
            # Adaptive competitive analysis based on context
            if market_context['emphasis'] == 'opportunity':
                # Growth-focused competitive view
                if competition_level == 'High':
                    competitors = ['Your Product', 'Market Leader', 'Fast Grower', 'Established Player', 'Others']
                    shares = [market_share, 30, 25, 15, 30-market_share]
                    growth_potential = [15, 8, 20, 5, 10]  # Your product has high growth potential
                else:
                    competitors = ['Your Product', 'Incumbent', 'New Entrant', 'Others']
                    shares = [market_share, 35, 20, 45-market_share]
                    growth_potential = [18, 5, 15, 8]
                
                # Create growth-focused visualization
                fig_temp, (ax_share, ax_growth) = plt.subplots(1, 2, figsize=(10, 4))
                
                # Market share pie
                colors = self.palettes['competitive'][:len(competitors)]
                ax_share.pie(shares, labels=competitors, autopct='%1.1f%%', colors=colors, startangle=90)
                ax_share.set_title('Current Market Share')
                
                # Growth potential bar
                bars = ax_growth.bar(competitors, growth_potential, color=colors)
                ax_growth.set_title('Growth Potential (%)')
                ax_growth.set_ylabel('Growth Rate')
                ax_growth.tick_params(axis='x', rotation=45)
                
                # Highlight your product
                bars[0].set_edgecolor('black')
                bars[0].set_linewidth(3)
                
                plt.tight_layout()
                
            else:
                # Standard competitive landscape
                if competition_level == 'High':
                    competitors = ['Your Product', 'Market Leader', 'Competitor A', 'Competitor B', 'Others']
                    shares = [market_share, 35, 20, 15, 30-market_share]
                else:
                    competitors = ['Your Product', 'Market Leader', 'Competitor A', 'Others']
                    shares = [market_share, 30, 25, 45-market_share]
                
                colors = self.palettes['competitive'][:len(competitors)]
                wedges, texts, autotexts = ax.pie(shares, labels=competitors, autopct='%1.1f%%',
                                                 colors=colors, startangle=90, 
                                                 explode=[0.1, 0, 0, 0] + ([0] if len(shares) > 4 else []))
                
                # Enhance your product slice
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
            
            title_suffix = f"({competition_level} Competition)"
            if hasattr(ax, 'set_title'):
                ax.set_title(f'Smart Competitive Analysis\n{title_suffix}', fontweight='bold')
            
        except Exception as e:
            ax.text(0.5, 0.5, 'Smart Competitive\nAnalysis Loading...', 
                   ha='center', va='center', transform=ax.transAxes)
    
    def _create_fallback_chart(self, product, country, chart_type):
        """Create fallback chart when main generation fails"""
        try:
            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, f'{chart_type}\n{product} → {country}\nChart Generation in Progress...', 
                    ha='center', va='center', fontsize=14, transform=plt.gca().transAxes,
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
            plt.axis('off')
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight', dpi=100, facecolor='white')
            buffer.seek(0)
            chart_b64 = base64.b64encode(buffer.getvalue()).decode()
            plt.close()
            
            return chart_b64
        except:
            return None

    def generate_trend_analysis_chart(self, market_intel, product, country, predicted_demand, confidence):
        """Generate comprehensive trend analysis chart"""
        try:
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig.suptitle(f'Market Trend Analysis: {product} → {country}', fontsize=16, fontweight='bold')
            
            # 1. Demand Forecast with Confidence Bands
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            growth_rate = market_intel.get('growth_potential', 12) / 100
            
            demand_forecast = []
            upper_bound = []
            lower_bound = []
            
            for i in range(12):
                base_demand = predicted_demand * (1 + growth_rate * i / 12)
                seasonal_factor = 1 + 0.1 * np.sin(2 * np.pi * i / 12)
                forecast = base_demand * seasonal_factor
                
                confidence_interval = forecast * (1 - confidence) * 0.5
                
                demand_forecast.append(forecast)
                upper_bound.append(forecast + confidence_interval)
                lower_bound.append(forecast - confidence_interval)
            
            ax1.plot(months, demand_forecast, marker='o', linewidth=3, color=self.colors['primary'], label='Forecast')
            ax1.fill_between(months, lower_bound, upper_bound, alpha=0.3, color=self.colors['primary'], label='Confidence Band')
            ax1.set_title('Demand Forecast with Confidence Bands', fontweight='bold')
            ax1.set_ylabel('Demand (Units)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)
            
            # 2. Market Share Evolution
            competitors = ['Your Product', 'Competitor A', 'Competitor B', 'Others']
            current_shares = [market_intel.get('market_share', 25), 30, 25, 20]
            projected_shares = [min(40, current_shares[0] * 1.3), 28, 22, 10]
            
            x = np.arange(len(competitors))
            width = 0.35
            
            ax2.bar(x - width/2, current_shares, width, label='Current', color=self.colors['warning'], alpha=0.8)
            ax2.bar(x + width/2, projected_shares, width, label='Projected', color=self.colors['success'], alpha=0.8)
            
            ax2.set_title('Market Share Evolution', fontweight='bold')
            ax2.set_ylabel('Market Share (%)')
            ax2.set_xticks(x)
            ax2.set_xticklabels(competitors, rotation=45)
            ax2.legend()
            ax2.grid(True, alpha=0.3, axis='y')
            
            # 3. Risk vs Opportunity Timeline
            timeline = ['Month 1', 'Month 3', 'Month 6', 'Month 12', 'Month 18', 'Month 24']
            risk_evolution = [market_intel.get('risk_score', 30) * (1 - i*0.1) for i in range(6)]
            opportunity_evolution = [50 + i*8 for i in range(6)]
            
            ax3_twin = ax3.twinx()
            line1 = ax3.plot(timeline, risk_evolution, marker='s', linewidth=2, color=self.colors['danger'], label='Risk Level')
            line2 = ax3_twin.plot(timeline, opportunity_evolution, marker='o', linewidth=2, color=self.colors['success'], label='Opportunity Score')
            
            ax3.set_title('Risk vs Opportunity Timeline', fontweight='bold')
            ax3.set_ylabel('Risk Level', color=self.colors['danger'])
            ax3_twin.set_ylabel('Opportunity Score', color=self.colors['success'])
            ax3.tick_params(axis='x', rotation=45)
            ax3.grid(True, alpha=0.3)
            
            # Combine legends
            lines1, labels1 = ax3.get_legend_handles_labels()
            lines2, labels2 = ax3_twin.get_legend_handles_labels()
            ax3.legend(lines1 + lines2, labels1 + labels2, loc='center right')
            
            # 4. Performance Metrics Dashboard
            metrics = ['Market\nPenetration', 'Customer\nSatisfaction', 'Brand\nAwareness', 'Price\nCompetitiveness', 'Quality\nRating']
            current_scores = [60, 75, 45, 80, 85]
            target_scores = [85, 90, 75, 85, 95]
            
            y_pos = np.arange(len(metrics))
            
            ax4.barh(y_pos - 0.2, current_scores, 0.4, label='Current', color=self.colors['info'], alpha=0.8)
            ax4.barh(y_pos + 0.2, target_scores, 0.4, label='Target', color=self.colors['success'], alpha=0.8)
            
            ax4.set_title('Performance Metrics Dashboard', fontweight='bold')
            ax4.set_xlabel('Score (%)')
            ax4.set_yticks(y_pos)
            ax4.set_yticklabels(metrics)
            ax4.legend()
            ax4.grid(True, alpha=0.3, axis='x')
            ax4.set_xlim(0, 100)
            
            plt.tight_layout()
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
            buffer.seek(0)
            chart_b64 = base64.b64encode(buffer.getvalue()).decode()
            plt.close()
            
            return chart_b64
            
        except Exception as e:
            print(f"Trend analysis chart error: {e}")
            return self._create_fallback_chart(product, country, "Market Trend Analysis")

# Global instance
ai_chart_generator = AIChartGenerator()