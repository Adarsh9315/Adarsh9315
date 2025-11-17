import pandas as pd
import numpy as np
import json
import os

# Create output directories
os.makedirs('./blackbox-analysis/visualization/', exist_ok=True)
os.makedirs('./blackbox-analysis/pdfs/', exist_ok=True)

# Phase 1: Load complete file and discover structure
print("=" * 80)
print("PHASE 1: LOADING DATA AND DISCOVERING STRUCTURE")
print("=" * 80)

# Load the Excel file
df = pd.read_excel('/vercel/sandbox/uploads/FSI-2023-DOWNLOAD.xlsx')

print(f"\nDataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")
print(f"\nColumn Names:")
for i, col in enumerate(df.columns, 1):
    print(f"  {i}. {col}")

print(f"\nData Types:")
print(df.dtypes)

print(f"\nFirst 5 rows:")
print(df.head())

print(f"\nLast 5 rows:")
print(df.tail())

print(f"\nBasic Statistics:")
print(df.describe())

print(f"\nMissing Values:")
print(df.isnull().sum())

# Save Phase 1 insights
phase1_insights = {
    "total_rows": int(df.shape[0]),
    "total_columns": int(df.shape[1]),
    "columns": list(df.columns),
    "data_types": {col: str(dtype) for col, dtype in df.dtypes.items()},
    "missing_values": {col: int(count) for col, count in df.isnull().sum().items()},
    "numeric_columns": list(df.select_dtypes(include=[np.number]).columns),
    "categorical_columns": list(df.select_dtypes(include=['object']).columns)
}

with open('/vercel/sandbox/phase1_insights.json', 'w') as f:
    json.dump(phase1_insights, f, indent=2)

print("\n✓ Phase 1 complete. Insights saved to phase1_insights.json")

# Phase 2: Deep Analysis
print("\n" + "=" * 80)
print("PHASE 2: DEEP ANALYSIS")
print("=" * 80)

# Identify indicator columns (all numeric columns except Year and Total)
indicator_cols = [col for col in df.columns if col.startswith(('S', 'C', 'E', 'P', 'X')) and ':' in col]
print(f"\nIndicator Columns ({len(indicator_cols)}):")
for col in indicator_cols:
    print(f"  - {col}")

# Analyze each indicator
print("\n" + "-" * 80)
print("INDICATOR STATISTICS")
print("-" * 80)

indicator_stats = {}
for col in indicator_cols:
    stats = {
        "mean": float(df[col].mean()),
        "median": float(df[col].median()),
        "std": float(df[col].std()),
        "min": float(df[col].min()),
        "max": float(df[col].max()),
        "range": float(df[col].max() - df[col].min()),
        "unique_values": int(df[col].nunique())
    }
    indicator_stats[col] = stats
    print(f"\n{col}:")
    print(f"  Mean: {stats['mean']:.2f}, Median: {stats['median']:.2f}, Std: {stats['std']:.2f}")
    print(f"  Range: [{stats['min']:.1f} - {stats['max']:.1f}], Unique: {stats['unique_values']}")

# Analyze Total FSI Score
print("\n" + "-" * 80)
print("TOTAL FSI SCORE ANALYSIS")
print("-" * 80)

print(f"\nTotal Score Range: {df['Total'].min():.1f} to {df['Total'].max():.1f}")
print(f"Mean: {df['Total'].mean():.2f}, Median: {df['Total'].median():.2f}")

# Categorize countries by fragility level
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

print("\nFragility Categories:")
for category, count in fragility_counts.items():
    print(f"  {category}: {count} countries ({count/len(df)*100:.1f}%)")

# Top 10 most fragile states (highest Total scores)
print("\n" + "-" * 80)
print("TOP 10 MOST FRAGILE STATES")
print("-" * 80)
top10 = df.nlargest(10, 'Total')
for idx, row in top10.iterrows():
    print(f"{row['Rank']:>4s}. {row['Country']:<30s} - Total: {row['Total']:.1f}")

# Top 10 least fragile states (lowest Total scores)
print("\n" + "-" * 80)
print("TOP 10 LEAST FRAGILE STATES (Most Stable)")
print("-" * 80)
bottom10 = df.nsmallest(10, 'Total')
for idx, row in bottom10.iterrows():
    print(f"{row['Rank']:>4s}. {row['Country']:<30s} - Total: {row['Total']:.1f}")

# Regional patterns (if identifiable from country names)
print("\n" + "-" * 80)
print("COUNTRY DISTRIBUTION")
print("-" * 80)
print(f"Total Countries Analyzed: {len(df)}")
print(f"Unique Years: {df['Year'].unique()}")

# Save Phase 2 insights
phase2_insights = {
    "indicator_statistics": indicator_stats,
    "total_score_stats": {
        "mean": float(df['Total'].mean()),
        "median": float(df['Total'].median()),
        "std": float(df['Total'].std()),
        "min": float(df['Total'].min()),
        "max": float(df['Total'].max())
    },
    "fragility_categories": {cat: int(count) for cat, count in fragility_counts.items()},
    "top_10_most_fragile": [
        {"rank": row['Rank'], "country": row['Country'], "total": float(row['Total'])}
        for _, row in df.nsmallest(10, 'Total').iterrows()
    ],
    "top_10_least_fragile": [
        {"rank": row['Rank'], "country": row['Country'], "total": float(row['Total'])}
        for _, row in df.nlargest(10, 'Total').iterrows()
    ]
}

with open('/vercel/sandbox/phase2_insights.json', 'w') as f:
    json.dump(phase2_insights, f, indent=2)

print("\n✓ Phase 2 complete. Insights saved to phase2_insights.json")

# Phase 3: Correlation Analysis
print("\n" + "=" * 80)
print("PHASE 3: CORRELATION ANALYSIS")
print("=" * 80)

# Calculate correlation matrix
correlation_matrix = df[indicator_cols].corr()

print("\nTop 10 Strongest Correlations (excluding self-correlations):")
# Get upper triangle of correlation matrix
corr_pairs = []
for i in range(len(indicator_cols)):
    for j in range(i+1, len(indicator_cols)):
        corr_pairs.append({
            'indicator1': indicator_cols[i],
            'indicator2': indicator_cols[j],
            'correlation': correlation_matrix.iloc[i, j]
        })

# Sort by absolute correlation value
corr_pairs_sorted = sorted(corr_pairs, key=lambda x: abs(x['correlation']), reverse=True)

for i, pair in enumerate(corr_pairs_sorted[:10], 1):
    print(f"{i:2d}. {pair['indicator1']:<35s} <-> {pair['indicator2']:<35s}: {pair['correlation']:6.3f}")

# Correlation with Total score
print("\n" + "-" * 80)
print("CORRELATION WITH TOTAL FSI SCORE")
print("-" * 80)

total_correlations = []
for col in indicator_cols:
    corr = df[col].corr(df['Total'])
    total_correlations.append({'indicator': col, 'correlation': corr})

total_correlations_sorted = sorted(total_correlations, key=lambda x: abs(x['correlation']), reverse=True)

print("\nIndicators ranked by correlation with Total FSI Score:")
for i, item in enumerate(total_correlations_sorted, 1):
    print(f"{i:2d}. {item['indicator']:<40s}: {item['correlation']:6.3f}")

# Save Phase 3 insights
phase3_insights = {
    "top_correlations": [
        {
            "indicator1": pair['indicator1'],
            "indicator2": pair['indicator2'],
            "correlation": float(pair['correlation'])
        }
        for pair in corr_pairs_sorted[:20]
    ],
    "total_score_correlations": [
        {
            "indicator": item['indicator'],
            "correlation": float(item['correlation'])
        }
        for item in total_correlations_sorted
    ]
}

with open('/vercel/sandbox/phase3_insights.json', 'w') as f:
    json.dump(phase3_insights, f, indent=2)

print("\n✓ Phase 3 complete. Insights saved to phase3_insights.json")
