import pandas as pd
import numpy as np
import json
import os

# Create output directory if it doesn't exist
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

print("=" * 80)
print("PHASE 2: Deep Analysis - Statistics, Patterns, and Insights")
print("=" * 80)

# Load the complete dataset
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')

# Identify indicator columns (all numeric columns except Year, Total, Rank)
indicator_cols = [col for col in df.columns if col.startswith(('S', 'C', 'E', 'P', 'X')) and ':' in col]

print(f"\n📊 Identified {len(indicator_cols)} FSI Indicators:")
for i, col in enumerate(indicator_cols, 1):
    print(f"  {i}. {col}")

# Statistical Analysis
print("\n" + "=" * 80)
print("STATISTICAL ANALYSIS")
print("=" * 80)

# Overall statistics
print("\n1. Overall FSI Score Statistics:")
print(f"   Mean Total Score: {df['Total'].mean():.2f}")
print(f"   Median Total Score: {df['Total'].median():.2f}")
print(f"   Std Deviation: {df['Total'].std():.2f}")
print(f"   Range: {df['Total'].min():.2f} - {df['Total'].max():.2f}")

# Top 10 most fragile states (highest Total scores)
print("\n2. Top 10 Most Fragile States (2023):")
top10 = df.nlargest(10, 'Total')
for idx, row in top10.iterrows():
    print(f"   {row['Rank']:>4s}. {row['Country']:<30s} - Total: {row['Total']:.1f}")

# Bottom 10 most stable states (lowest Total scores)
print("\n3. Top 10 Most Stable States (2023):")
bottom10 = df.nsmallest(10, 'Total')
for idx, row in bottom10.iterrows():
    print(f"   {row['Rank']:>4s}. {row['Country']:<30s} - Total: {row['Total']:.1f}")

# Indicator Analysis
print("\n4. Average Scores by Indicator:")
indicator_stats = {}
for col in indicator_cols:
    avg = df[col].mean()
    std = df[col].std()
    min_val = df[col].min()
    max_val = df[col].max()
    indicator_stats[col] = {
        'mean': float(avg),
        'std': float(std),
        'min': float(min_val),
        'max': float(max_val)
    }
    print(f"   {col:<40s}: Mean={avg:.2f}, Std={std:.2f}, Range=[{min_val:.1f}, {max_val:.1f}]")

# Find countries with extreme scores
print("\n5. Countries with Maximum Scores (10.0) in Each Indicator:")
for col in indicator_cols:
    max_countries = df[df[col] == 10.0]['Country'].tolist()
    if max_countries:
        print(f"   {col}:")
        for country in max_countries[:5]:  # Limit to first 5
            print(f"      - {country}")
        if len(max_countries) > 5:
            print(f"      ... and {len(max_countries) - 5} more")

# Correlation Analysis
print("\n6. Correlation Between Indicators and Total Score:")
correlations = {}
for col in indicator_cols:
    corr = df[col].corr(df['Total'])
    correlations[col] = float(corr)
    print(f"   {col:<40s}: {corr:.3f}")

# Identify most correlated indicators
sorted_corr = sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True)
print("\n7. Top 5 Indicators Most Correlated with Total Fragility:")
for i, (col, corr) in enumerate(sorted_corr[:5], 1):
    print(f"   {i}. {col}: {corr:.3f}")

# Regional/Grouping Analysis (by score ranges)
print("\n8. Distribution by Fragility Level:")
df['Fragility_Level'] = pd.cut(df['Total'], 
                                bins=[0, 30, 60, 90, 120],
                                labels=['Very Stable', 'Stable', 'Warning', 'Alert'])
level_counts = df['Fragility_Level'].value_counts().sort_index()
for level, count in level_counts.items():
    pct = (count / len(df)) * 100
    print(f"   {level:<15s}: {count:>3d} countries ({pct:>5.1f}%)")

# Additional insights
print("\n9. Indicator with Highest Average Score:")
avg_scores = {col: df[col].mean() for col in indicator_cols}
highest_indicator = max(avg_scores, key=avg_scores.get)
print(f"   {highest_indicator}: {avg_scores[highest_indicator]:.2f}")

print("\n10. Indicator with Lowest Average Score:")
lowest_indicator = min(avg_scores, key=avg_scores.get)
print(f"   {lowest_indicator}: {avg_scores[lowest_indicator]:.2f}")

# Save deep analysis insights
deep_insights = {
    "total_countries": int(len(df)),
    "year": 2023,
    "overall_statistics": {
        "mean_total": float(df['Total'].mean()),
        "median_total": float(df['Total'].median()),
        "std_total": float(df['Total'].std()),
        "min_total": float(df['Total'].min()),
        "max_total": float(df['Total'].max())
    },
    "top_10_most_fragile": [
        {"rank": row['Rank'], "country": row['Country'], "total": float(row['Total'])}
        for _, row in df.nlargest(10, 'Total').iterrows()
    ],
    "top_10_most_stable": [
        {"rank": row['Rank'], "country": row['Country'], "total": float(row['Total'])}
        for _, row in df.nsmallest(10, 'Total').iterrows()
    ],
    "indicator_statistics": indicator_stats,
    "indicator_correlations": correlations,
    "fragility_level_distribution": {
        str(level): int(count) for level, count in level_counts.items()
    },
    "highest_avg_indicator": highest_indicator,
    "lowest_avg_indicator": lowest_indicator
}

with open('/vercel/sandbox/fsi_deep_insights.json', 'w') as f:
    json.dump(deep_insights, f, indent=2)

print("\n✓ Phase 2 Complete: Deep insights saved to fsi_deep_insights.json")
