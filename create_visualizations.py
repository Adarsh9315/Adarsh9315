import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Image, PageBreak, Spacer, Paragraph, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10

# Create output directories
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

print("=" * 80)
print("CREATING VISUALIZATIONS FOR FSI 2023 DATA")
print("=" * 80)

# Load data
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')
indicator_cols = [col for col in df.columns if col.startswith(('S', 'C', 'E', 'P', 'X')) and ':' in col]

# Chart 1: Distribution of Total FSI Scores
print("\n1. Creating Total FSI Score Distribution...")
fig, ax = plt.subplots(figsize=(12, 6))
ax.hist(df['Total'], bins=30, color='steelblue', edgecolor='black', alpha=0.7)
ax.axvline(df['Total'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["Total"].mean():.1f}')
ax.axvline(df['Total'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df["Total"].median():.1f}')
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Countries', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Fragile States Index (FSI) 2023 Scores', fontsize=14, fontweight='bold', pad=20)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/01_fsi_distribution.png', bbox_inches='tight')
plt.close()

# Chart 2: Top 20 Most Fragile States
print("2. Creating Top 20 Most Fragile States chart...")
top20 = df.nlargest(20, 'Total').sort_values('Total')
fig, ax = plt.subplots(figsize=(12, 10))
colors_map = plt.cm.Reds(np.linspace(0.4, 0.9, len(top20)))
bars = ax.barh(top20['Country'], top20['Total'], color=colors_map, edgecolor='black')
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title('Top 20 Most Fragile States (2023)', fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)
for i, (idx, row) in enumerate(top20.iterrows()):
    ax.text(row['Total'] + 1, i, f"{row['Total']:.1f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/02_top20_fragile.png', bbox_inches='tight')
plt.close()

# Chart 3: Top 20 Most Stable States
print("3. Creating Top 20 Most Stable States chart...")
bottom20 = df.nsmallest(20, 'Total').sort_values('Total', ascending=False)
fig, ax = plt.subplots(figsize=(12, 10))
colors_map = plt.cm.Greens(np.linspace(0.4, 0.9, len(bottom20)))
bars = ax.barh(bottom20['Country'], bottom20['Total'], color=colors_map, edgecolor='black')
ax.set_xlabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title('Top 20 Most Stable States (2023)', fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)
for i, (idx, row) in enumerate(bottom20.iterrows()):
    ax.text(row['Total'] + 0.5, i, f"{row['Total']:.1f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/03_top20_stable.png', bbox_inches='tight')
plt.close()

# Chart 4: Indicator Averages
print("4. Creating Indicator Averages chart...")
indicator_means = df[indicator_cols].mean().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(12, 8))
colors_map = plt.cm.viridis(np.linspace(0.2, 0.9, len(indicator_means)))
bars = ax.barh(range(len(indicator_means)), indicator_means.values, color=colors_map, edgecolor='black')
ax.set_yticks(range(len(indicator_means)))
ax.set_yticklabels([col.split(': ')[1] if ': ' in col else col for col in indicator_means.index], fontsize=10)
ax.set_xlabel('Average Score', fontsize=12, fontweight='bold')
ax.set_title('Average Scores by FSI Indicator (2023)', fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)
for i, val in enumerate(indicator_means.values):
    ax.text(val + 0.1, i, f"{val:.2f}", va='center', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/04_indicator_averages.png', bbox_inches='tight')
plt.close()

# Chart 5: Correlation Heatmap
print("5. Creating Correlation Heatmap...")
correlation_matrix = df[indicator_cols].corr()
fig, ax = plt.subplots(figsize=(14, 12))
# Shorten labels for better display
short_labels = [col.split(': ')[1] if ': ' in col else col for col in indicator_cols]
sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0,
            square=True, linewidths=0.5, cbar_kws={"shrink": 0.8},
            xticklabels=short_labels, yticklabels=short_labels, ax=ax)
ax.set_title('Correlation Matrix of FSI Indicators (2023)', fontsize=14, fontweight='bold', pad=20)
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/05_correlation_heatmap.png', bbox_inches='tight')
plt.close()

# Chart 6: Fragility Categories Pie Chart
print("6. Creating Fragility Categories pie chart...")
def categorize_fragility(score):
    if score >= 90:
        return "Very High Alert"
    elif score >= 60:
        return "High Alert"
    elif score >= 30:
        return "Alert"
    else:
        return "Sustainable"

df['Fragility_Category'] = df['Total'].apply(categorize_fragility)
fragility_counts = df['Fragility_Category'].value_counts()

fig, ax = plt.subplots(figsize=(10, 8))
colors_pie = ['#d62728', '#ff7f0e', '#ffbb78', '#2ca02c']
wedges, texts, autotexts = ax.pie(fragility_counts.values, labels=fragility_counts.index,
                                    autopct='%1.1f%%', startangle=90, colors=colors_pie,
                                    textprops={'fontsize': 11, 'weight': 'bold'})
ax.set_title('Distribution of Countries by Fragility Category (2023)', fontsize=14, fontweight='bold', pad=20)
# Add count to labels
for i, (label, count) in enumerate(zip(fragility_counts.index, fragility_counts.values)):
    texts[i].set_text(f'{label}\n({count} countries)')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/06_fragility_categories.png', bbox_inches='tight')
plt.close()

# Chart 7: Box Plot of All Indicators
print("7. Creating Box Plot of all indicators...")
fig, ax = plt.subplots(figsize=(14, 8))
df_indicators = df[indicator_cols].copy()
df_indicators.columns = [col.split(': ')[1] if ': ' in col else col for col in df_indicators.columns]
bp = ax.boxplot([df_indicators[col].values for col in df_indicators.columns],
                 labels=df_indicators.columns, patch_artist=True)
for patch, color in zip(bp['boxes'], plt.cm.Set3(np.linspace(0, 1, len(df_indicators.columns)))):
    patch.set_facecolor(color)
ax.set_ylabel('Score', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Scores Across FSI Indicators (2023)', fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right', fontsize=9)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/07_indicators_boxplot.png', bbox_inches='tight')
plt.close()

# Chart 8: Scatter Plot - Total Score vs Top Correlated Indicator
print("8. Creating Scatter Plot...")
top_corr_indicator = 'P2: Public Services'
fig, ax = plt.subplots(figsize=(12, 8))
scatter = ax.scatter(df[top_corr_indicator], df['Total'], c=df['Total'],
                     cmap='RdYlGn_r', s=100, alpha=0.6, edgecolors='black')
ax.set_xlabel(top_corr_indicator, fontsize=12, fontweight='bold')
ax.set_ylabel('Total FSI Score', fontsize=12, fontweight='bold')
ax.set_title(f'Total FSI Score vs {top_corr_indicator} (2023)', fontsize=14, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3)
# Add regression line
z = np.polyfit(df[top_corr_indicator], df['Total'], 1)
p = np.poly1d(z)
ax.plot(df[top_corr_indicator], p(df[top_corr_indicator]), "r--", linewidth=2, label='Trend Line')
ax.legend(fontsize=10)
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Total FSI Score', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/08_scatter_total_vs_public_services.png', bbox_inches='tight')
plt.close()

# Chart 9: Radar Chart for Top 5 Most Fragile States
print("9. Creating Radar Chart for Top 5 Most Fragile States...")
top5 = df.nlargest(5, 'Total')
categories = [col.split(': ')[1] if ': ' in col else col for col in indicator_cols]
N = len(categories)

angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]

fig, ax = plt.subplots(figsize=(12, 12), subplot_kw=dict(projection='polar'))
colors_radar = plt.cm.Set1(np.linspace(0, 1, 5))

for idx, (i, row) in enumerate(top5.iterrows()):
    values = row[indicator_cols].values.tolist()
    values += values[:1]
    ax.plot(angles, values, 'o-', linewidth=2, label=row['Country'], color=colors_radar[idx])
    ax.fill(angles, values, alpha=0.15, color=colors_radar[idx])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=9)
ax.set_ylim(0, 10)
ax.set_title('Indicator Profiles: Top 5 Most Fragile States (2023)', fontsize=14, fontweight='bold', pad=30)
ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10)
ax.grid(True)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/09_radar_top5_fragile.png', bbox_inches='tight')
plt.close()

# Chart 10: Stacked Bar Chart - Indicator Contribution for Top 10
print("10. Creating Stacked Bar Chart...")
top10_stacked = df.nlargest(10, 'Total').sort_values('Total')
fig, ax = plt.subplots(figsize=(14, 10))

# Prepare data for stacking
bottom = np.zeros(len(top10_stacked))
colors_stack = plt.cm.tab20(np.linspace(0, 1, len(indicator_cols)))

for i, col in enumerate(indicator_cols):
    values = top10_stacked[col].values
    ax.barh(top10_stacked['Country'], values, left=bottom, label=col.split(': ')[1] if ': ' in col else col,
            color=colors_stack[i], edgecolor='white', linewidth=0.5)
    bottom += values

ax.set_xlabel('Cumulative Score', fontsize=12, fontweight='bold')
ax.set_title('Indicator Breakdown: Top 10 Most Fragile States (2023)', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8, ncol=1)
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/10_stacked_bar_top10.png', bbox_inches='tight')
plt.close()

print("\n✓ All visualizations created successfully!")
print(f"  Saved to: ./blackbox-analysis/visualization/")

# Create PDF Report
print("\n" + "=" * 80)
print("CREATING PDF REPORT")
print("=" * 80)

pdf_path = './blackbox-analysis/pdfs/FSI_2023_Analysis_Report.pdf'
doc = SimpleDocTemplate(pdf_path, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
story = []
styles = getSampleStyleSheet()

# Custom styles
title_style = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=24,
    textColor=colors.HexColor('#1f77b4'),
    spaceAfter=30,
    alignment=TA_CENTER,
    fontName='Helvetica-Bold'
)

heading_style = ParagraphStyle(
    'CustomHeading',
    parent=styles['Heading2'],
    fontSize=16,
    textColor=colors.HexColor('#2ca02c'),
    spaceAfter=12,
    spaceBefore=12,
    fontName='Helvetica-Bold'
)

# Title Page
story.append(Paragraph("Fragile States Index 2023", title_style))
story.append(Paragraph("Comprehensive Data Analysis Report", styles['Heading2']))
story.append(Spacer(1, 0.3*inch))
story.append(Paragraph(f"Total Countries Analyzed: {len(df)}", styles['Normal']))
story.append(Paragraph(f"Analysis Date: 2023", styles['Normal']))
story.append(PageBreak())

# Add all visualizations
viz_files = [
    ('01_fsi_distribution.png', 'Distribution of FSI Scores'),
    ('02_top20_fragile.png', 'Top 20 Most Fragile States'),
    ('03_top20_stable.png', 'Top 20 Most Stable States'),
    ('04_indicator_averages.png', 'Average Scores by Indicator'),
    ('05_correlation_heatmap.png', 'Correlation Matrix'),
    ('06_fragility_categories.png', 'Fragility Categories Distribution'),
    ('07_indicators_boxplot.png', 'Indicator Score Distributions'),
    ('08_scatter_total_vs_public_services.png', 'Total Score vs Public Services'),
    ('09_radar_top5_fragile.png', 'Top 5 Fragile States Profile'),
    ('10_stacked_bar_top10.png', 'Indicator Breakdown - Top 10')
]

for viz_file, viz_title in viz_files:
    story.append(Paragraph(viz_title, heading_style))
    story.append(Spacer(1, 0.1*inch))
    img_path = f'./blackbox-analysis/visualization/{viz_file}'
    img = Image(img_path, width=7*inch, height=5*inch)
    story.append(img)
    story.append(PageBreak())

# Build PDF
doc.build(story)

print(f"\n✓ PDF Report created successfully!")
print(f"  Saved to: {pdf_path}")
print("\n" + "=" * 80)
print("VISUALIZATION COMPLETE")
print("=" * 80)
