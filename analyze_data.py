import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image
import json

# Create directories for outputs
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

# Load the data
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')

# Phase 1: Load complete file, discover structure
print("Phase 1: Data Structure Discovery")
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Data types:\n{df.dtypes}")
print(f"First 5 rows:\n{df.head()}")
print(f"Last 5 rows:\n{df.tail()}")

# Convert numeric columns to float
numeric_cols = [col for col in df.columns if col not in ['Country', 'Year', 'Rank']]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Phase 2: Deep analysis (unique values, stats, patterns)
print("\nPhase 2: Deep Analysis")
print(f"Unique countries: {df['Country'].nunique()}")
print(f"Years covered: {df['Year'].unique()}")
print(f"Rank range: {df['Rank'].min()} to {df['Rank'].max()}")

# Statistical summary
print(f"\nStatistical Summary:\n{df.describe()}")

# Top 10 most fragile countries
top_10_fragile = df.nlargest(10, 'Total')[['Country', 'Total', 'Rank']]
print(f"\nTop 10 Most Fragile Countries:\n{top_10_fragile}")

# Phase 3: Detect structure changes, find groupings
print("\nPhase 3: Structure Analysis and Groupings")

# Correlation analysis
correlation_matrix = df[numeric_cols].corr()
print(f"Correlation with Total Fragility:\n{correlation_matrix['Total'].sort_values(ascending=False)}")

# Group by regions (if we can infer from country names)
# For simplicity, let's categorize by continent based on common knowledge
african_countries = ['Somalia', 'Yemen', 'South Sudan', 'Congo Democratic Republic', 'Syria', 'Afghanistan', 'Sudan', 'Central African Republic', 'Chad', 'Haiti', 'Ethiopia', 'Myanmar', 'Mali', 'Guinea', 'Nigeria', 'Zimbabwe', 'Libya', 'Ukraine', 'Eritrea', 'Burundi', 'Burkina Faso', 'Mozambique', 'Cameroon', 'Niger', 'Lebanon', 'Uganda', 'Iraq', 'Congo Republic', 'Venezuela', 'Sri Lanka', 'Guinea Bissau', 'Pakistan', 'Liberia', 'Palestine', 'Kenya', 'Cote d\'Ivoire', 'Mauritania', 'North Korea', 'Angola', 'Iran', 'Bangladesh', 'Equatorial Guinea', 'Malawi', 'Rwanda', 'Comoros', 'Djibouti', 'Togo', 'Zambia', 'Madagascar', 'Egypt', 'Sierra Leone', 'Turkey', 'Russia', 'Cambodia', 'Nepal', 'Solomon Islands', 'Honduras', 'Swaziland', 'Colombia', 'Papua New Guinea', 'Philippines', 'Nicaragua', 'Timor-Leste', 'Guatemala', 'Tanzania', 'Lesotho', 'Gambia', 'Jordan', 'Kyrgyz Republic', 'Laos', 'Brazil', 'Tajikistan', 'India', 'Benin', 'Peru', 'Azerbaijan', 'Bosnia and Herzegovina', 'South Africa', 'Georgia', 'Senegal', 'Bolivia', 'Fiji', 'Algeria', 'Belarus', 'Mexico', 'Sao Tome and Principe', 'Ecuador', 'Micronesia', 'El Salvador', 'Morocco', 'Thailand', 'Serbia', 'Armenia', 'Moldova', 'Uzbekistan', 'Bhutan', 'Tunisia', 'Indonesia', 'Gabon', 'Saudi Arabia']

# Actually, let's use a simpler approach - group by total fragility levels
df['Fragility_Level'] = pd.cut(df['Total'], bins=[0, 50, 70, 90, 120], labels=['Low', 'Medium', 'High', 'Very High'])
fragility_groups = df.groupby('Fragility_Level').size()
print(f"\nFragility Level Distribution:\n{fragility_groups}")

# Phase 4: Save insights to JSON
insights = {
    'total_countries': len(df),
    'year': df['Year'].iloc[0],
    'top_fragile_country': df.loc[df['Total'].idxmax(), 'Country'],
    'least_fragile_country': df.loc[df['Total'].idxmin(), 'Country'],
    'average_fragility': df['Total'].mean(),
    'median_fragility': df['Total'].median(),
    'correlation_insights': correlation_matrix['Total'].sort_values(ascending=False).head(5).to_dict(),
    'fragility_distribution': fragility_groups.to_dict()
}

with open('/vercel/sandbox/insights.json', 'w') as f:
    json.dump(insights, f, indent=4)

# Now create visualizations

# 1. Top 10 Most Fragile Countries Bar Chart
plt.figure(figsize=(12, 8))
top_10 = df.nlargest(10, 'Total')
sns.barplot(x='Total', y='Country', data=top_10, palette='Reds_r')
plt.title('Top 10 Most Fragile Countries (2023)', fontsize=16)
plt.xlabel('Fragility Index Score')
plt.ylabel('Country')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/top_10_fragile.png', dpi=300, bbox_inches='tight')
plt.close()

# 2. Distribution of Fragility Scores
plt.figure(figsize=(10, 6))
sns.histplot(df['Total'], bins=20, kde=True, color='red')
plt.title('Distribution of Fragility Index Scores (2023)', fontsize=16)
plt.xlabel('Fragility Score')
plt.ylabel('Number of Countries')
plt.axvline(df['Total'].mean(), color='black', linestyle='--', label=f'Mean: {df["Total"].mean():.1f}')
plt.legend()
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/fragility_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# 3. Correlation Heatmap
plt.figure(figsize=(12, 10))
mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
sns.heatmap(correlation_matrix, mask=mask, annot=False, cmap='coolwarm', center=0, square=True)
plt.title('Correlation Matrix of Fragility Indicators', fontsize=16)
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/correlation_heatmap.png', dpi=300, bbox_inches='tight')
plt.close()

# 4. Scatter Plot: Economic Inequality vs Total Fragility
plt.figure(figsize=(10, 6))
sns.scatterplot(x='E2: Economic Inequality', y='Total', data=df, alpha=0.7)
plt.title('Economic Inequality vs Total Fragility', fontsize=16)
plt.xlabel('Economic Inequality Score')
plt.ylabel('Total Fragility Score')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/economic_inequality_vs_fragility.png', dpi=300, bbox_inches='tight')
plt.close()

# 5. Box Plot of Key Indicators
key_indicators = ['P1: State Legitimacy', 'P2: Public Services', 'P3: Human Rights', 'C1: Security Apparatus', 'C2: Factionalized Elites']
plt.figure(figsize=(12, 8))
df_melted = df[key_indicators].melt(var_name='Indicator', value_name='Score')
sns.boxplot(x='Indicator', y='Score', data=df_melted, palette='Set2')
plt.title('Distribution of Key Fragility Indicators', fontsize=16)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('./blackbox-analysis/visualization/key_indicators_boxplot.png', dpi=300, bbox_inches='tight')
plt.close()

# 6. Interactive Plotly: Top 20 Countries
fig = px.bar(top_10, x='Country', y='Total', title='Top 10 Most Fragile Countries (2023)',
             labels={'Total': 'Fragility Index Score', 'Country': 'Country'})
fig.write_image('./blackbox-analysis/visualization/top_10_interactive.png', engine='kaleido')

# 7. Radar Chart for Top Fragile Country (Somalia)
categories = ['S1: Demographic Pressures', 'S2: Refugees and IDPs', 'C3: Group Grievance', 'E3: Human Flight and Brain Drain', 'E2: Economic Inequality', 'E1: Economy', 'P1: State Legitimacy', 'P2: Public Services', 'P3: Human Rights', 'C1: Security Apparatus', 'C2: Factionalized Elites', 'X1: External Intervention']
somalia_values = df[df['Country'] == 'Somalia'][categories].values.flatten().tolist()
somalia_values += somalia_values[:1]  # Close the loop
categories += categories[:1]

fig = go.Figure()
fig.add_trace(go.Scatterpolar(
    r=somalia_values,
    theta=categories,
    fill='toself',
    name='Somalia'
))
fig.update_layout(
    polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
    showlegend=False,
    title='Fragility Profile: Somalia (Most Fragile Country)'
)
fig.write_image('./blackbox-analysis/visualization/somalia_radar.png', engine='kaleido')

# Generate PDF Report
c = canvas.Canvas('./blackbox-analysis/pdfs/visualizations_report.pdf', pagesize=letter)
width, height = letter

# Title Page
c.setFont("Helvetica-Bold", 24)
c.drawString(100, height - 100, "Fragile States Index 2023 Analysis Report")
c.setFont("Helvetica", 12)
c.drawString(100, height - 130, f"Analysis Date: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
c.drawString(100, height - 150, f"Total Countries Analyzed: {len(df)}")
c.drawString(100, height - 170, f"Year: {df['Year'].iloc[0]}")
c.showPage()

# Add visualizations
images = [
    './blackbox-analysis/visualization/top_10_fragile.png',
    './blackbox-analysis/visualization/fragility_distribution.png',
    './blackbox-analysis/visualization/correlation_heatmap.png',
    './blackbox-analysis/visualization/economic_inequality_vs_fragility.png',
    './blackbox-analysis/visualization/key_indicators_boxplot.png',
    './blackbox-analysis/visualization/somalia_radar.png'
]

for img_path in images:
    if os.path.exists(img_path):
        img = Image.open(img_path)
        img_width, img_height = img.size
        # Scale image to fit page
        scale = min(width / img_width, (height - 100) / img_height) * 0.8
        new_width = img_width * scale
        new_height = img_height * scale
        x = (width - new_width) / 2
        y = (height - new_height) / 2
        c.drawImage(img_path, x, y, width=new_width, height=new_height)
        c.showPage()

c.save()

print("Analysis complete. Check ./blackbox-analysis/ for visualizations and PDF report.")
print("Insights saved to insights.json")