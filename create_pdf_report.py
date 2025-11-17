from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import os
from datetime import datetime

print("=" * 80)
print("CREATING PDF VISUALIZATION REPORT")
print("=" * 80)

# Create PDF
pdf_path = './blackbox-analysis/pdfs/FSI_2023_Analysis_Report.pdf'
doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                        rightMargin=0.5*inch, leftMargin=0.5*inch,
                        topMargin=0.5*inch, bottomMargin=0.5*inch)

# Container for the 'Flowable' objects
elements = []

# Define styles
styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=24,
    textColor=colors.HexColor('#2c3e50'),
    spaceAfter=30,
    alignment=TA_CENTER,
    fontName='Helvetica-Bold'
)

heading_style = ParagraphStyle(
    'CustomHeading',
    parent=styles['Heading2'],
    fontSize=16,
    textColor=colors.HexColor('#34495e'),
    spaceAfter=12,
    spaceBefore=12,
    fontName='Helvetica-Bold'
)

normal_style = ParagraphStyle(
    'CustomNormal',
    parent=styles['Normal'],
    fontSize=11,
    alignment=TA_JUSTIFY,
    spaceAfter=12
)

# Title Page
elements.append(Spacer(1, 1.5*inch))
title = Paragraph("Fragile States Index (FSI) 2023<br/>Comprehensive Data Analysis Report", title_style)
elements.append(title)
elements.append(Spacer(1, 0.3*inch))

subtitle = Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", 
                     ParagraphStyle('subtitle', parent=styles['Normal'], fontSize=12, alignment=TA_CENTER))
elements.append(subtitle)
elements.append(Spacer(1, 0.5*inch))

intro_text = """
This report presents a comprehensive analysis of the Fragile States Index (FSI) 2023 dataset, 
which ranks 179 countries based on their levels of fragility across 12 key indicators. The FSI 
is a critical tool for highlighting pressures experienced by states and assessing their vulnerability 
to conflict or collapse.
"""
elements.append(Paragraph(intro_text, normal_style))
elements.append(PageBreak())

# Table of Contents
elements.append(Paragraph("Table of Contents", heading_style))
toc_data = [
    ["1.", "Distribution of FSI Scores"],
    ["2.", "Top 20 Most Fragile States"],
    ["3.", "Top 20 Most Stable States"],
    ["4.", "Average Scores by Indicator"],
    ["5.", "Correlation Heatmap"],
    ["6.", "Indicator Correlation Analysis"],
    ["7.", "Fragility Level Distribution"],
    ["8.", "Indicator Score Distributions"],
    ["9.", "Scatter Plot Analysis"],
    ["10.", "Radar Chart Comparison"]
]
toc_table = Table(toc_data, colWidths=[0.5*inch, 6*inch])
toc_table.setStyle(TableStyle([
    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
    ('FONTSIZE', (0, 0), (-1, -1), 11),
    ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
]))
elements.append(toc_table)
elements.append(PageBreak())

# Visualization pages
viz_files = [
    ('01_fsi_distribution.png', 'Distribution of FSI Scores', 
     'This histogram shows the distribution of total FSI scores across all 179 countries. The mean score is 65.83 and the median is 68.20, indicating a slight left skew with more countries experiencing higher fragility levels.'),
    
    ('02_top20_fragile.png', 'Top 20 Most Fragile States', 
     'Somalia ranks as the most fragile state with a score of 111.9, followed by Yemen (108.9) and South Sudan (108.5). These countries face severe challenges across multiple indicators including demographic pressures, refugees, and state legitimacy.'),
    
    ('03_top20_stable.png', 'Top 20 Most Stable States', 
     'Norway is the most stable country with a score of only 14.5, followed by Iceland (15.7) and Finland (16.0). These Nordic countries demonstrate strong performance across all stability indicators.'),
    
    ('04_indicator_averages.png', 'Average Scores by Indicator', 
     'Factionalized Elites has the highest average score (6.62), indicating this is a widespread challenge globally. Refugees and IDPs has the lowest average (4.76), though it remains a critical issue in conflict zones.'),
    
    ('05_correlation_heatmap.png', 'Correlation Heatmap', 
     'This heatmap reveals strong positive correlations between most indicators and the total FSI score. Public Services, Security Apparatus, and Factionalized Elites show the strongest correlations (>0.88).'),
    
    ('06_indicator_correlation.png', 'Indicator Correlation with Total Score', 
     'Public Services shows the highest correlation (0.897) with total fragility, followed by Security Apparatus (0.882) and Factionalized Elites (0.876). This suggests these factors are critical drivers of state fragility.'),
    
    ('07_fragility_levels.png', 'Fragility Level Distribution', 
     'The majority of countries (46.9%) fall in the Warning category (scores 60-90), while 16.8% are in Alert status (>90). Only 10.1% of countries are classified as Very Stable (<30).'),
    
    ('08_indicator_boxplot.png', 'Distribution of Scores Across Indicators', 
     'Box plots reveal the spread and outliers for each indicator. Most indicators show wide distributions, indicating significant variation in country performance across different dimensions of fragility.'),
    
    ('09_scatter_top_indicator.png', 'Relationship: Public Services vs Total FSI', 
     'This scatter plot demonstrates the strong linear relationship between Public Services scores and total FSI scores (r=0.897), confirming it as the most predictive single indicator of overall state fragility.'),
    
    ('10_radar_comparison.png', 'Radar Chart: Fragile vs Stable States', 
     'The radar chart starkly contrasts the average profiles of the top 5 most fragile states versus the top 5 most stable states across all 12 indicators, showing consistently high scores for fragile states and low scores for stable states.')
]

for viz_file, title, description in viz_files:
    elements.append(Paragraph(title, heading_style))
    elements.append(Paragraph(description, normal_style))
    elements.append(Spacer(1, 0.2*inch))
    
    img_path = f'./blackbox-analysis/visualization/{viz_file}'
    if os.path.exists(img_path):
        img = Image(img_path, width=7*inch, height=5*inch, kind='proportional')
        elements.append(img)
    else:
        elements.append(Paragraph(f"[Image not found: {viz_file}]", normal_style))
    
    elements.append(PageBreak())

# Conclusion
elements.append(Paragraph("Key Findings and Conclusions", heading_style))
conclusion_text = """
<b>1. Global Fragility Landscape:</b> The FSI 2023 data reveals that nearly two-thirds of countries (63.7%) 
are experiencing warning or alert levels of fragility, highlighting widespread global instability.<br/><br/>

<b>2. Most Critical Indicators:</b> Public Services, Security Apparatus, and Factionalized Elites emerge as 
the strongest predictors of state fragility, with correlations exceeding 0.87 with total scores.<br/><br/>

<b>3. Regional Patterns:</b> The most fragile states are concentrated in Sub-Saharan Africa and the Middle East, 
while the most stable states are predominantly Nordic and Western European countries.<br/><br/>

<b>4. Indicator Interdependence:</b> The high correlations between indicators suggest that fragility is a 
systemic issue - weakness in one area often correlates with weakness in others.<br/><br/>

<b>5. Policy Implications:</b> Addressing state fragility requires comprehensive approaches that tackle multiple 
dimensions simultaneously, with particular focus on improving public services, strengthening security institutions, 
and reducing elite factionalization.<br/><br/>

<b>Data Source:</b> Fragile States Index 2023, The Fund for Peace<br/>
<b>Analysis Date:</b> """ + datetime.now().strftime('%B %d, %Y') + """<br/>
<b>Total Countries Analyzed:</b> 179
"""
elements.append(Paragraph(conclusion_text, normal_style))

# Build PDF
doc.build(elements)

print(f"\n✓ PDF Report created successfully: {pdf_path}")
print("=" * 80)
