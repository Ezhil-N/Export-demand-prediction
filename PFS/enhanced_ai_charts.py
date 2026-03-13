"""
Enhanced AI Charts Generator
Advanced chart generation with AI-powered insights and dynamic visualizations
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

plt.style.use('default')
sns.set_palette("husl")

class EnhancedAICharts:
    def __init__(self):
        self.colors = {
            'primary': '#3b82f6', 'success': '#10b981', 'warning': '#f59e0b',
            'danger': '#ef4444', 'info': '#06b6d4', 'purple': '#8b5cf6'
        }
        
    def generate_ai_dashboard(self, market_intel, product, country, predicted_demand, confidence):
        """Generate AI-powered dashboard with contextual intelligence"""
        try:
            fig = plt.figure(figsize=(18, 12))
            gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)
            
            growth_rate = market_intel.get('growth_potential', 12)
            fig.suptitle(f'Enhanced AI Market Dashboard\n{product} → {country} | Growth: {growth_rate:.1f}%', 
                        fontsize=16, fontweight='bold')
            
            # AI Opportunity Matrix
            ax1 = fig.add_subplot(gs[0, 0])
            self._create_ai_opportunity_matrix(ax1, market_intel, predicted_demand, confidence)
            
            # Smart Growth Projection
            ax2 = fig.add_subplot(gs[0, 1])
            self._create_smart_growth_chart(ax2, market_intel, predicted_demand)
            
            # AI Risk Radar
            ax3 = fig.add_subplot(gs[0, 2], projection='polar')
            self._create_ai_risk_radar(ax3, market_intel, confidence)
            
            # Revenue Intelligence
            ax4 = fig.add_subplot(gs[1, :])
            self._create_revenue_intelligence(ax4, market_intel, predicted_demand)
            
            # AI Insights Panel
            ax5 = fig.add_subplot(gs[2, :])
            self._create_ai_insights_panel(ax5, market_intel, product, country)
            
            plt.tight_layout()
            return self._save_to_base64(fig)
            
        except Exception as e:
            print(f"AI Dashboard error: {e}")
            return self._create_fallback_chart(product, country)
    
    def _create_ai_opportunity_matrix(self, ax, market_intel, predicted_demand, confidence):
        """AI-powered opportunity matrix with smart positioning"""
        market_size = min(100, market_intel.get('market_size', 5000) / 100)
        growth_score = market_intel.get('growth_potential', 12) * 4
        opportunity = (market_size + growth_score) / 2
        readiness = (100 - market_intel.get('risk_score', 30) + confidence * 100) / 2
        
        ax.axhline(50, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(50, color='gray', linestyle='--', alpha=0.5)
        
        size = predicted_demand / 8
        ax.scatter([opportunity], [readiness], s=size, c=self.colors['success'], 
                  alpha=0.8, edgecolors='darkgreen', linewidth=3)
        
        # AI-generated quadrant labels
        labels = [('High Readiness\nLow Opportunity', 25, 75, 'lightblue'),
                 ('AI EXPANSION ZONE\nHigh Potential', 75, 75, 'lightgreen'),
                 ('Research Phase\nBuild Readiness', 25, 25, 'lightyellow'),
                 ('High Risk\nHigh Reward', 75, 25, 'orange')]
        
        for label, x, y, color in labels:
            ax.text(x, y, label, ha='center', va='center',
                   bbox=dict(boxstyle='round', facecolor=color, alpha=0.8),
                   fontweight='bold' if 'EXPANSION' in label else 'normal')
        
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_xlabel('AI Opportunity Score')
        ax.set_ylabel('Market Readiness')
        ax.set_title('AI Opportunity Matrix', fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _create_smart_growth_chart(self, ax, market_intel, predicted_demand):
        """Smart growth projection with AI predictions"""
        quarters = ['Q1', 'Q2', 'Q3', 'Q4', 'Q1+1', 'Q2+1']
        growth_rate = market_intel.get('growth_potential', 12) / 100
        
        projections = []
        for i, q in enumerate(quarters):
            seasonal = 1.2 if 'Q4' in q else 1.0
            growth = (1 + growth_rate) ** (i / 4)
            projections.append(predicted_demand * growth * seasonal)
        
        ax.plot(quarters, projections, marker='o', linewidth=3, 
               color=self.colors['primary'], markersize=8)
        ax.fill_between(quarters, projections, alpha=0.3, color=self.colors['primary'])
        
        # AI trend line
        z = np.polyfit(range(len(quarters)), projections, 2)
        trend = np.poly1d(z)
        ax.plot(quarters, trend(range(len(quarters))), '--', 
               color=self.colors['danger'], linewidth=2, label='AI Trend')
        
        ax.set_title('Smart Growth Projection', fontweight='bold')
        ax.set_ylabel('Demand (Units)')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _create_ai_risk_radar(self, ax, market_intel, confidence):
        """AI-powered risk assessment radar"""
        categories = ['Market\nVolatility', 'Competition\nIntensity', 'Economic\nRisk', 
                     'Operational\nRisk', 'Technology\nRisk', 'Regulatory\nRisk']
        
        base_risk = market_intel.get('risk_score', 30)
        risk_scores = [base_risk * factor for factor in [0.9, 1.1, 0.8, 1.0, 0.7, 1.2]]
        
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        risk_scores += risk_scores[:1]
        angles += angles[:1]
        
        ax.plot(angles, risk_scores, 'o-', linewidth=2, color=self.colors['danger'])
        ax.fill(angles, risk_scores, alpha=0.25, color=self.colors['danger'])
        
        # AI mitigation potential
        mitigation = [max(15, score * 0.6) for score in risk_scores[:-1]] + [max(15, risk_scores[0] * 0.6)]
        ax.plot(angles, mitigation, 'o-', linewidth=2, color=self.colors['success'], label='AI Mitigation')
        ax.fill(angles, mitigation, alpha=0.15, color=self.colors['success'])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories)
        ax.set_ylim(0, 100)
        ax.set_title('AI Risk Assessment', fontweight='bold', pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    
    def _create_revenue_intelligence(self, ax, market_intel, predicted_demand):
        """AI-driven revenue intelligence timeline"""
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        price_range = market_intel.get('optimal_price_range', {'min': 100, 'max': 200})
        avg_price = (price_range['min'] + price_range['max']) / 2
        
        revenues = []
        for i, month in enumerate(months):
            seasonal = 1.3 if i >= 9 else 1.0  # Q4 peak
            growth = (1 + market_intel.get('growth_potential', 12)/100) ** (i / 12)
            monthly_demand = predicted_demand * growth * seasonal
            revenues.append(monthly_demand * avg_price)
        
        bars = ax.bar(months, revenues, color=self.colors['success'], alpha=0.8)
        
        # AI prediction confidence bands
        upper_bound = [r * 1.2 for r in revenues]
        lower_bound = [r * 0.8 for r in revenues]
        ax.fill_between(months, lower_bound, upper_bound, alpha=0.2, color=self.colors['warning'])
        
        ax.set_title('AI Revenue Intelligence Timeline', fontweight='bold', fontsize=14)
        ax.set_ylabel('Revenue ($)')
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3, axis='y')
    
    def _create_ai_insights_panel(self, ax, market_intel, product, country):
        """AI-generated insights summary panel"""
        ax.axis('off')
        
        # AI-generated insights
        growth_rate = market_intel.get('growth_potential', 12)
        risk_score = market_intel.get('risk_score', 30)
        
        insights = [
            f"🚀 AI Analysis: Strong growth potential ({growth_rate:.1f}%) for {product}",
            f"🎯 Market Entry: {country} shows optimal conditions for expansion",
            f"⚡ Risk Level: {risk_score:.0f}% - Manageable with proper strategy",
            f"💰 Revenue Opportunity: Premium pricing strategy recommended",
            f"🌍 Competitive Edge: Quality differentiation key success factor",
            f"📈 Growth Timeline: 18-month market penetration achievable"
        ]
        
        # Create insight boxes
        for i, insight in enumerate(insights):
            row, col = divmod(i, 2)
            x, y = 0.02 + col * 0.5, 0.8 - row * 0.25
            
            colors = [self.colors['success'], self.colors['primary'], self.colors['warning'], 
                     self.colors['purple'], self.colors['info'], self.colors['danger']]
            
            rect = patches.Rectangle((x, y), 0.45, 0.15, linewidth=2, 
                                   edgecolor=colors[i], facecolor=colors[i], alpha=0.1)
            ax.add_patch(rect)
            
            clean_insight = insight.replace('🚀', '').replace('🎯', '').replace('⚡', '').replace('💰', '').replace('🌍', '').replace('📈', '').strip()
            ax.text(x + 0.01, y + 0.075, clean_insight, fontsize=11, fontweight='bold', 
                   va='center', wrap=True)
        
        ax.text(0.5, 0.95, 'AI Market Intelligence Insights', ha='center', va='center', 
               fontsize=16, fontweight='bold', transform=ax.transAxes)
    
    def _save_to_base64(self, fig):
        """Save figure to base64 string"""
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close(fig)
        return chart_b64
    
    def _create_fallback_chart(self, product, country):
        """Simple fallback chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, f'Enhanced AI Charts\n{product} → {country}\nGenerating...', 
               ha='center', va='center', fontsize=14, transform=ax.transAxes,
               bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        ax.axis('off')
        return self._save_to_base64(fig)

# Global instance
enhanced_ai_charts = EnhancedAICharts()