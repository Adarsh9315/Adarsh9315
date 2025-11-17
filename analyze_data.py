import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import json
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image

# Create directories
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

# Phase 1: Load complete file, discover structure
print("Phase 1: Loading data and discovering structure")
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Data types:\n{df.dtypes}")
print(f"First 5 rows:\n{df.head()}")
print(f"Last 5 rows:\n{df.tail()}")

# Convert numeric columns to float
numeric_cols = [col for col in df.columns if col not in ['Country', 'Year', 'Rank']]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

print(f"After conversion, data types:\n{df.dtypes}")

# Phase 2: Deep analysis
print("\nPhase 2: Deep analysis")
print(f"Summary statistics:\n{df.describe()}")
print(f"Missing values:\n{df.isnull().sum()}")

# Unique values in categorical columns
print(f"Unique countries: {df['Country'].nunique()}")
print(f"Years: {df['Year'].unique()}")

# Top 10 countries by Total score
top_10 = df.nlargest(10, 'Total')[['Country', 'Total', 'Rank']]
print(f"Top 10 fragile countries:\n{top_10}")

# Bottom 10 (most stable)
bottom_10 = df.nsmallest(10, 'Total')[['Country', 'Total', 'Rank']]
print(f"Bottom 10 (most stable) countries:\n{bottom_10}")

# Correlation matrix
corr_matrix = df[numeric_cols].corr()
print(f"Correlation with Total:\n{corr_matrix['Total'].sort_values(ascending=False)}")

# Phase 3: Detect structure changes, find groupings
print("\nPhase 3: Structure changes and groupings")

# Check for any patterns in ranks
print(f"Rank distribution:\n{df['Rank'].value_counts().head(10)}")

# Group by regions if possible, but since no region column, perhaps by score ranges
df['Stability_Level'] = pd.cut(df['Total'], bins=[0, 40, 60, 80, 120], labels=['Very Stable', 'Stable', 'Warning', 'Alert'])
print(f"Stability levels:\n{df['Stability_Level'].value_counts()}")

# Average scores by stability level
avg_by_level = df.groupby('Stability_Level')[numeric_cols].mean()
print(f"Average scores by stability level:\n{avg_by_level}")

# Phase 4: Save insights to JSON
insights = {
    'shape': df.shape,
    'columns': list(df.columns),
    'data_types': df.dtypes.to_dict(),
    'summary_stats': df.describe().to_dict(),
    'missing_values': df.isnull().sum().to_dict(),
    'unique_countries': df['Country'].nunique(),
    'years': df['Year'].unique().tolist(),
    'top_10_fragile': top_10.to_dict('records'),
    'bottom_10_stable': bottom_10.to_dict('records'),
    'correlations_with_total': corr_matrix['Total'].sort_values(ascending=False).to_dict(),
    'stability_levels': df['Stability_Level'].value_counts().to_dict(),
    'avg_by_level': avg_by_level.to_dict()
}

with open('insights.json', 'w') as f:
    json.dump(insights, f, indent=4)

print("Insights saved to insights.json")

# Visualizations
print("\nCreating visualizations...")

# 1. Bar chart of top 10 fragile countries
fig1 = px.bar(top_10, x='Country', y='Total', title='Top 10 Most Fragile Countries (2023)', color='Total', color_continuous_scale='Reds')
fig1.write_image('./blackbox-analysis/visualization/top_10_fragile.png')

# 2. Histogram of Total scores
fig2 = px.histogram(df, x='Total', title='Distribution of Fragile States Index Scores', nbins=20)
fig2.write_image('./blackbox-analysis/visualization/total_distribution.png')

# 3. Correlation heatmap
plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('Correlation Matrix of FSI Indicators')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/correlation_heatmap.png', dpi=300)
plt.close()

# 4. Scatter plot: Total vs key indicators
key_indicators = ['P1: State Legitimacy', 'C1: Security Apparatus', 'E1: Economy']
fig4 = make_subplots(rows=1, cols=3, subplot_titles=key_indicators)
for i, ind in enumerate(key_indicators):
    fig4.add_trace(go.Scatter(x=df[ind], y=df['Total'], mode='markers', name=ind), row=1, col=i+1)
fig4.update_layout(title='Total FSI Score vs Key Indicators')
fig4.write_image('./blackbox-analysis/visualization/total_vs_indicators.png')

# 5. Box plot by stability level
melted = df.melt(id_vars=['Stability_Level'], value_vars=numeric_cols[:5], var_name='Indicator', value_name='Score')
fig5 = px.box(melted, x='Stability_Level', y='Score', color='Indicator', title='Indicator Scores by Stability Level')
fig5.write_image('./blackbox-analysis/visualization/boxplot_by_level.png')

# 6. Line plot of average scores by level (bar chart instead)
avg_by_level_plot = avg_by_level.reset_index().melt(id_vars='Stability_Level', var_name='Indicator', value_name='Average Score')
fig6 = px.bar(avg_by_level_plot, x='Stability_Level', y='Average Score', color='Indicator', title='Average Indicator Scores by Stability Level', barmode='group')
fig6.write_image('./blackbox-analysis/visualization/avg_scores_by_level.png')

# Create PDF report
print("Creating PDF report...")
c = canvas.Canvas('./blackbox-analysis/pdfs/fsi_analysis_report.pdf', pagesize=letter)
width, height = letter

# Title page
c.setFont("Helvetica-Bold", 24)
c.drawString(100, height - 100, "Fragile States Index 2023 Analysis Report")
c.setFont("Helvetica", 12)
c.drawString(100, height - 130, f"Generated on: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
c.drawString(100, height - 150, f"Data source: FSI-2023-DOWNLOAD.xlsx")
c.drawString(100, height - 170, f"Total countries analyzed: {len(df)}")

# Add visualizations
images = [
    './blackbox-analysis/visualization/top_10_fragile.png',
    './blackbox-analysis/visualization/total_distribution.png',
    './blackbox-analysis/visualization/correlation_heatmap.png',
    './blackbox-analysis/visualization/total_vs_indicators.png',
    './blackbox-analysis/visualization/boxplot_by_level.png',
    './blackbox-analysis/visualization/avg_scores_by_level.png'
]

y_position = height - 200
for img_path in images:
    if os.path.exists(img_path):
        img = Image.open(img_path)
        img_width, img_height = img.size
        scale = min(400 / img_width, 300 / img_height)
        scaled_width = img_width * scale
        scaled_height = img_height * scale
        c.drawImage(img_path, 50, y_position - scaled_height, width=scaled_width, height=scaled_height)
        y_position -= scaled_height + 50
        if y_position < 100:
            c.showPage()
            y_position = height - 50

c.save()

print("PDF report saved to ./blackbox-analysis/pdfs/fsi_analysis_report.pdf")

# Create analysis.md
with open('analysis.md', 'w') as f:
    f.write("# Fragile States Index 2023 Analysis\n\n")
    f.write("## Overview\n")
    f.write(f"This report analyzes the Fragile States Index (FSI) data for 2023, covering {len(df)} countries.\n\n")
    f.write("## Key Findings\n")
    f.write("### Top 10 Most Fragile Countries\n")
    f.write(top_10.to_markdown(index=False) + "\n\n")
    f.write("### Bottom 10 Most Stable Countries\n")
    f.write(bottom_10.to_markdown(index=False) + "\n\n")
    f.write("### Stability Levels Distribution\n")
    f.write(df['Stability_Level'].value_counts().to_markdown() + "\n\n")
    f.write("### Correlations with Total FSI Score\n")
    f.write(corr_matrix['Total'].sort_values(ascending=False).to_markdown() + "\n\n")
    f.write("## Methodology\n")
    f.write("The analysis was performed using Python with pandas, matplotlib, seaborn, and plotly libraries.\n")
    f.write("Data was loaded from the Excel file, cleaned, and analyzed for patterns and correlations.\n\n")
    f.write("## Visualizations\n")
    f.write("Several charts were generated to visualize the data:\n")
    f.write("- Bar chart of top 10 fragile countries\n")
    f.write("- Histogram of FSI score distribution\n")
    f.write("- Correlation heatmap\n")
    f.write("- Scatter plots of key indicators vs total score\n")
    f.write("- Box plots by stability level\n")
    f.write("- Average scores by stability level\n\n")
    f.write("All visualizations are saved as PNG files in the ./blackbox-analysis/visualization/ directory.\n")
    f.write("A comprehensive PDF report is available at ./blackbox-analysis/pdfs/fsi_analysis_report.pdf.\n")

print("Analysis complete. Check analysis.md, insights.json, and the PDF report.")