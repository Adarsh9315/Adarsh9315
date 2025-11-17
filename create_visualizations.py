import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from math import pi

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10

# Create output directories
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

print("=" * 80)
print("CREATING COMPREHENSIVE VISUALIZATIONS")
print("=" * 80)

# Load data
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')

# Identify indicator columns
indicator_cols = [col for col in df.columns if col.startswith(('S', 'C', 'E', 'P', 'X')) and ':' in col]

# 1. Distribution of Total FSI Scores
print("\n1. Creating distribution histogram...")
fig, ax = plt.subplots(figsize=(12, 6))
ax.hist(df['Total'], bins=30, color='#e74c3c', alpha=0.7, edgecolor='black')
ax.axvline(df['Total'].mean(), color='blue', linestyle='--', linewidth=2, label=f'Mean: {df["Total"].mean():.1f}')
ax.axvline(df['Total'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df["Total"].median():.1f}')
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Countries', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Fragile States Index (FSI) 2023 Scores', fontsize=14, fontweight='bold', pad=20)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/01_fsi_distribution.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 01_fsi_distribution.png")

# 2. Top 20 Most Fragile States
print("\n2. Creating top 20 most fragile states bar chart...")
top20 = df.nlargest(20, 'Total')
fig, ax = plt.subplots(figsize=(12, 10))
colors = plt.cm.Reds(np.linspace(0.4, 0.9, 20))
bars = ax.barh(range(20), top20['Total'].values, color=colors, edgecolor='black', linewidth=0.5)
ax.set_yticks(range(20))
ax.set_yticklabels(top20['Country'].values, fontsize=10)
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title('Top 20 Most Fragile States (FSI 2023)', fontsize=14, fontweight='bold', pad=20)
ax.invert_yaxis()
ax.grid(True, alpha=0.3, axis='x')
for i, (idx, row) in enumerate(top20.iterrows()):
    ax.text(row['Total'] + 1, i, f"{row['Total']:.1f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/02_top20_fragile.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 02_top20_fragile.png")

# 3. Top 20 Most Stable States
print("\n3. Creating top 20 most stable states bar chart...")
bottom20 = df.nsmallest(20, 'Total')
fig, ax = plt.subplots(figsize=(12, 10))
colors = plt.cm.Greens(np.linspace(0.4, 0.9, 20))
bars = ax.barh(range(20), bottom20['Total'].values, color=colors, edgecolor='black', linewidth=0.5)
ax.set_yticks(range(20))
ax.set_yticklabels(bottom20['Country'].values, fontsize=10)
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title('Top 20 Most Stable States (FSI 2023)', fontsize=14, fontweight='bold', pad=20)
ax.invert_yaxis()
ax.grid(True, alpha=0.3, axis='x')
for i, (idx, row) in enumerate(bottom20.iterrows()):
    ax.text(row['Total'] + 0.5, i, f"{row['Total']:.1f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/03_top20_stable.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 03_top20_stable.png")

# 4. Average Scores by Indicator
print("\n4. Creating indicator averages bar chart...")
avg_scores = {col: df[col].mean() for col in indicator_cols}
sorted_indicators = sorted(avg_scores.items(), key=lambda x: x[1], reverse=True)
indicator_names = [item[0].split(': ')[1] if ': ' in item[0] else item[0] for item in sorted_indicators]
indicator_values = [item[1] for item in sorted_indicators]

fig, ax = plt.subplots(figsize=(12, 8))
colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(indicator_names)))
bars = ax.barh(range(len(indicator_names)), indicator_values, color=colors, edgecolor='black', linewidth=0.5)
ax.set_yticks(range(len(indicator_names)))
ax.set_yticklabels(indicator_names, fontsize=10)
ax.set_xlabel('Average Score', fontsize=12, fontweight='bold')
ax.set_title('Average Scores by FSI Indicator (2023)', fontsize=14, fontweight='bold', pad=20)
ax.invert_yaxis()
ax.grid(True, alpha=0.3, axis='x')
for i, val in enumerate(indicator_values):
    ax.text(val + 0.1, i, f"{val:.2f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/04_indicator_averages.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 04_indicator_averages.png")

# 5. Correlation Heatmap
print("\n5. Creating correlation heatmap...")
correlation_matrix = df[indicator_cols + ['Total']].corr()
fig, ax = plt.subplots(figsize=(14, 12))
sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0,
            square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title('Correlation Matrix: FSI Indicators and Total Score', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/05_correlation_heatmap.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 05_correlation_heatmap.png")

# 6. Indicator Correlation with Total Score
print("\n6. Creating indicator correlation bar chart...")
correlations = {col: df[col].corr(df['Total']) for col in indicator_cols}
sorted_corr = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
corr_names = [item[0].split(': ')[1] if ': ' in item[0] else item[0] for item in sorted_corr]
corr_values = [item[1] for item in sorted_corr]

fig, ax = plt.subplots(figsize=(12, 8))
colors = ['#2ecc71' if v > 0.85 else '#3498db' if v > 0.80 else '#f39c12' for v in corr_values]
bars = ax.barh(range(len(corr_names)), corr_values, color=colors, edgecolor='black', linewidth=0.5)
ax.set_yticks(range(len(corr_names)))
ax.set_yticklabels(corr_names, fontsize=10)
ax.set_xlabel('Correlation with Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title('Indicator Correlation with Total Fragility Score', fontsize=14, fontweight='bold', pad=20)
ax.invert_yaxis()
ax.grid(True, alpha=0.3, axis='x')
ax.axvline(0.85, color='red', linestyle='--', alpha=0.5, label='High Correlation (>0.85)')
for i, val in enumerate(corr_values):
    ax.text(val - 0.02, i, f"{val:.3f}", va='center', ha='right', fontsize=9, color='white', fontweight='bold')
ax.legend()
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/06_indicator_correlation.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 06_indicator_correlation.png")

# 7. Fragility Level Distribution
print("\n7. Creating fragility level pie chart...")
df['Fragility_Level'] = pd.cut(df['Total'], 
                                bins=[0, 30, 60, 90, 120],
                                labels=['Very Stable', 'Stable', 'Warning', 'Alert'])
level_counts = df['Fragility_Level'].value_counts()

fig, ax = plt.subplots(figsize=(10, 8))
colors = ['#2ecc71', '#3498db', '#f39c12', '#e74c3c']
wedges, texts, autotexts = ax.pie(level_counts.values, labels=level_counts.index, autopct='%1.1f%%',
                                    colors=colors, startangle=90, textprops={'fontsize': 12, 'fontweight': 'bold'})
ax.set_title('Distribution of Countries by Fragility Level (FSI 2023)', fontsize=14, fontweight='bold', pad=20)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontsize(11)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/07_fragility_levels.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 07_fragility_levels.png")

# 8. Box Plot of All Indicators
print("\n8. Creating box plot of all indicators...")
fig, ax = plt.subplots(figsize=(14, 8))
indicator_data = [df[col].values for col in indicator_cols]
indicator_labels = [col.split(': ')[1] if ': ' in col else col for col in indicator_cols]
bp = ax.boxplot(indicator_data, tick_labels=indicator_labels, patch_artist=True, showmeans=True)
for patch, color in zip(bp['boxes'], plt.cm.Set3(np.linspace(0, 1, len(indicator_cols)))):
    patch.set_facecolor(color)
ax.set_ylabel('Score', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Scores Across FSI Indicators', fontsize=14, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3, axis='y')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/08_indicator_boxplot.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 08_indicator_boxplot.png")

# 9. Scatter Plot: Total Score vs Top Correlated Indicator
print("\n9. Creating scatter plot...")
top_indicator = max(correlations, key=correlations.get)
fig, ax = plt.subplots(figsize=(12, 8))
scatter = ax.scatter(df[top_indicator], df['Total'], c=df['Total'], cmap='RdYlGn_r', 
                     s=100, alpha=0.6, edgecolors='black', linewidth=0.5)
ax.set_xlabel(top_indicator, fontsize=12, fontweight='bold')
ax.set_ylabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title(f'Relationship: {top_indicator} vs Total FSI Score', fontsize=14, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3)
# Add trend line
z = np.polyfit(df[top_indicator], df['Total'], 1)
p = np.poly1d(z)
ax.plot(df[top_indicator], p(df[top_indicator]), "r--", alpha=0.8, linewidth=2, label=f'Trend Line (r={correlations[top_indicator]:.3f})')
ax.legend()
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Total FSI Score', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/09_scatter_top_indicator.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 09_scatter_top_indicator.png")

# 10. Radar Chart for Top 5 Most Fragile vs Top 5 Most Stable (using matplotlib)
print("\n10. Creating radar chart comparison...")
top5_fragile = df.nlargest(5, 'Total')
top5_stable = df.nsmallest(5, 'Total')

# Calculate averages
avg_fragile = top5_fragile[indicator_cols].mean().values
avg_stable = top5_stable[indicator_cols].mean().values

categories = [col.split(': ')[1] if ': ' in col else col for col in indicator_cols]
N = len(categories)

# Compute angle for each axis
angles = [n / float(N) * 2 * pi for n in range(N)]
avg_fragile = list(avg_fragile)
avg_fragile += avg_fragile[:1]
avg_stable = list(avg_stable)
avg_stable += avg_stable[:1]
angles += angles[:1]

# Plot
fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(projection='polar'))
ax.plot(angles, avg_fragile, 'o-', linewidth=2, label='Top 5 Most Fragile', color='red')
ax.fill(angles, avg_fragile, alpha=0.25, color='red')
ax.plot(angles, avg_stable, 'o-', linewidth=2, label='Top 5 Most Stable', color='green')
ax.fill(angles, avg_stable, alpha=0.25, color='green')

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, size=10)
ax.set_ylim(0, 10)
ax.set_title('Radar Chart: Average Indicator Scores\nTop 5 Most Fragile vs Top 5 Most Stable States', 
             fontsize=14, fontweight='bold', pad=30)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
ax.grid(True)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/10_radar_comparison.png', bbox_inches='tight')
plt.close()
print("   ✓ Saved: 10_radar_comparison.png")

print("\n" + "=" * 80)
print("✓ ALL VISUALIZATIONS CREATED SUCCESSFULLY!")
print("=" * 80)
