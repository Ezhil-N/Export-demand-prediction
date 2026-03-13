import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# Sample data for Market Intelligence Report
product = "Electronics"
country = "Germany"
predicted_demand = 15000
confidence = 0.85
market_growth = 12.5

# Create Market Opportunity Dashboard
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(f'Market Intelligence Report - {product} in {country}', fontsize=16, fontweight='bold')

# 1. Market Size Evolution
years = ['2023', '2024', '2025', '2026']
market_sizes = [12000, 15000, 16875, 18984]
ax1.bar(years, market_sizes, color='#2563eb', alpha=0.8)
ax1.set_title('Market Size Evolution', fontweight='bold')
ax1.set_ylabel('Market Size (Units)')
for i, v in enumerate(market_sizes):
    ax1.text(i, v + 200, f'{v:,}', ha='center', fontweight='bold')

# 2. Opportunity Score Gauge
opportunity_score = 78
theta = np.linspace(0, np.pi, 100)
r = np.ones_like(theta)
ax2.plot(theta, r, color='lightgray', linewidth=20, alpha=0.3)
score_theta = theta[:int(opportunity_score)]
ax2.plot(score_theta, r[:len(score_theta)], color='#10b981', linewidth=20)
ax2.text(0, 0, f'{opportunity_score}%', ha='center', va='center', fontsize=24, fontweight='bold')
ax2.text(0, -0.3, 'Opportunity Score', ha='center', va='center', fontsize=12)
ax2.set_xlim(-0.2, np.pi + 0.2)
ax2.set_ylim(-0.5, 1.2)
ax2.axis('off')
ax2.set_title('Market Opportunity Score', fontweight='bold')

# 3. Market Segments
segments = ['Premium', 'Mid-Range', 'Budget', 'Niche']
segment_sizes = [25, 40, 30, 5]
colors = ['#8b5cf6', '#2563eb', '#f59e0b', '#06b6d4']
ax3.pie(segment_sizes, labels=segments, autopct='%1.1f%%', colors=colors, startangle=90)
ax3.set_title('Market Segmentation', fontweight='bold')

# 4. Regional Demand Distribution
regions = ['North', 'South', 'East', 'West', 'Central']
demand_by_region = [4500, 3000, 3750, 2250, 1500]
bars = ax4.barh(regions, demand_by_region, color='#10b981', alpha=0.8)
ax4.set_title('Regional Demand Distribution', fontweight='bold')
ax4.set_xlabel('Demand (Units)')
for i, v in enumerate(demand_by_region):
    ax4.text(v + 100, i, f'{v:,}', va='center', fontweight='bold')

plt.tight_layout()
plt.savefig('market_intelligence_chart.png', dpi=150, bbox_inches='tight')
plt.show()

print("✅ Market Intelligence Chart generated and saved as 'market_intelligence_chart.png'")