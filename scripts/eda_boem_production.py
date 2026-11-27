"""
EDA script for BOEM Monthly Production Data (mv_productiondata.txt).
Part of Offshore Supply Logistics Performance Analysis.
"""

import os
import json
import hashlib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

def compute_file_hash(filepath):
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            hasher.update(chunk)
    return hasher.hexdigest()

def main():
    print("=" * 70)
    print("STARTING EDA: BOEM Monthly Production Data (mv_productiondata.txt)")
    print("=" * 70)

    orig_path = "mv_productiondata.txt"
    raw_path = "data/raw/boem/mv_productiondata.txt"
    reports_fig_dir = "reports/figures"
    reports_dir = "reports"
    os.makedirs(reports_fig_dir, exist_ok=True)

    # 1. Integrity check
    print("\n--- 1. INTEGRITY & RECORD COUNT VALIDATION ---")
    orig_hash = compute_file_hash(orig_path)
    raw_hash = compute_file_hash(raw_path)
    orig_size = os.path.getsize(orig_path)
    raw_size = os.path.getsize(raw_path)

    print(f"Original file: {orig_path} (Size: {orig_size:,} bytes, MD5: {orig_hash})")
    print(f"Raw copy file: {raw_path} (Size: {raw_size:,} bytes, MD5: {raw_hash})")
    assert orig_hash == raw_hash, "MD5 mismatch between original and raw copy!"
    print(">> INTEGRITY CHECK PASSED: Byte-level and hash match 100%.")

    # Read dataset
    print("\n--- 2. LOADING DATASET WITH PANDAS ---")
    df = pd.read_csv(raw_path, quotechar='"')
    record_count = len(df)
    print(f"Total Rows: {record_count:,}")
    print(f"Total Columns: {len(df.columns)}")
    print(f"Column Names: {list(df.columns)}")
    print(f"Memory Usage: {df.memory_usage(deep=True).sum() / (1024*1024):.2f} MB")

    # 3. Missing Value, Duplicates, and Validity
    print("\n--- 3. DATA QUALITY: MISSING VALUES, DUPLICATES & VALIDITY ---")
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / record_count) * 100
    missing_df = pd.DataFrame({'Missing_Count': missing_counts, 'Missing_Pct': missing_pct})
    print("Missing values per column:")
    print(missing_df[missing_df['Missing_Count'] > 0])

    exact_duplicates = df.duplicated().sum()
    print(f"\nExact duplicate rows: {exact_duplicates}")

    # Business key duplicate check: LEASE_NUMBER + PROD_YEAR + PROD_MONTH
    key_dups = df.duplicated(subset=['LEASE_NUMBER', 'PROD_YEAR', 'PROD_MONTH']).sum()
    print(f"Duplicates on business key (LEASE_NUMBER, PROD_YEAR, PROD_MONTH): {key_dups:,}")

    # Check validity of Year and Month
    invalid_months = df[~df['PROD_MONTH'].between(1, 12)]
    print(f"Invalid months count: {len(invalid_months)}")

    year_min, year_max = df['PROD_YEAR'].min(), df['PROD_YEAR'].max()
    print(f"Year range: {year_min} to {year_max}")
    print(f"Records with year > 2024: {(df['PROD_YEAR'] > 2024).sum()}")

    # Check negative production values
    numeric_prod_cols = [
        'LEASE_OIL_PROD', 'LEASE_GWG_PROD', 'LEASE_CONDN_PROD',
        'LEASE_OWG_PROD', 'LEASE_WTR_PROD', 'LEASE_PROD_COMP'
    ]
    negative_counts = {}
    for col in numeric_prod_cols:
        neg = (df[col] < 0).sum()
        negative_counts[col] = neg
    print("Negative values per numeric column:", negative_counts)

    # 4. Inactive vs Active production analysis (Zero production)
    print("\n--- 4. ZERO-VALUE (INACTIVE) MONTHS ANALYSIS ---")
    zero_stats = {}
    for col in numeric_prod_cols:
        zero_cnt = (df[col] == 0).sum()
        zero_stats[col] = {
            'zero_count': int(zero_cnt),
            'zero_pct': round(float(zero_cnt / record_count * 100), 2)
        }
        print(f"  {col}: {zero_cnt:,} rows with 0 ({zero_stats[col]['zero_pct']}%)")

    all_zero_mask = (
        (df['LEASE_OIL_PROD'] == 0) &
        (df['LEASE_GWG_PROD'] == 0) &
        (df['LEASE_CONDN_PROD'] == 0) &
        (df['LEASE_OWG_PROD'] == 0) &
        (df['LEASE_WTR_PROD'] == 0)
    )
    print(f"Records with ZERO production across all hydrocarbons & water: {all_zero_mask.sum():,} ({all_zero_mask.sum()/record_count*100:.2f}%)")

    # 5. Production Statistics & Distributions
    print("\n--- 5. DESCRIPTIVE STATISTICS (ALL ROWS vs ACTIVE ONLY) ---")
    stats_all = df[numeric_prod_cols].describe().T
    print("Overall Statistics:")
    print(stats_all[['mean', 'std', 'min', '50%', 'max']])

    # Compute total gas: GWG (Gas-Well Gas) + OWG (Oil-Well Gas)
    df['TOTAL_GAS_PROD'] = df['LEASE_GWG_PROD'] + df['LEASE_OWG_PROD']

    # 6. Annual Aggregate Trends
    print("\n--- 6. ANNUAL PRODUCTION AGGREGATES & TRENDS ---")
    annual = df.groupby('PROD_YEAR').agg({
        'LEASE_OIL_PROD': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_CONDN_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum',
        'LEASE_NUMBER': 'nunique',
        'LEASE_PROD_COMP': 'sum'
    }).rename(columns={'LEASE_NUMBER': 'ACTIVE_LEASES', 'LEASE_PROD_COMP': 'TOTAL_COMPLETIONS'})

    peak_oil_year = annual['LEASE_OIL_PROD'].idxmax()
    peak_gas_year = annual['TOTAL_GAS_PROD'].idxmax()
    peak_water_year = annual['LEASE_WTR_PROD'].idxmax()
    print(f"Peak Oil Year: {peak_oil_year} ({annual.loc[peak_oil_year, 'LEASE_OIL_PROD'] / 1e6:.2f} Million STB)")
    print(f"Peak Gas Year: {peak_gas_year} ({annual.loc[peak_gas_year, 'TOTAL_GAS_PROD'] / 1e6:.2f} Million MCF)")
    print(f"Peak Produced Water Year: {peak_water_year} ({annual.loc[peak_water_year, 'LEASE_WTR_PROD'] / 1e6:.2f} Million BBL)")

    # 7. Logistics Relevance: Water-to-Oil Ratio (WOR) & High Demand Leases
    annual['WATER_OIL_RATIO'] = annual['LEASE_WTR_PROD'] / annual['LEASE_OIL_PROD'].replace(0, np.nan)

    # Top 10 producing leases by cumulative oil
    lease_cum = df.groupby('LEASE_NUMBER').agg({
        'LEASE_OIL_PROD': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum',
        'PROD_YEAR': ['min', 'max', 'count']
    })
    lease_cum.columns = ['CUM_OIL_STB', 'CUM_GAS_MCF', 'CUM_WTR_BBL', 'FIRST_YEAR', 'LAST_YEAR', 'ACTIVE_MONTHS']
    top10_oil_leases = lease_cum.sort_values(by='CUM_OIL_STB', ascending=False).head(10)
    print("\nTop 10 Oil Producing Leases (Logistics Hub Candidates):")
    print(top10_oil_leases[['CUM_OIL_STB', 'CUM_GAS_MCF', 'FIRST_YEAR', 'LAST_YEAR', 'ACTIVE_MONTHS']])

    # 8. Visualizations Generation
    print("\n--- 8. GENERATING CHARTS ---")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    
    # Plot 1: Annual Production Trends (1980-2024 for cleaner visualization)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    annual_plot = annual.loc[1980:2024]

    # Oil
    axes[0, 0].plot(annual_plot.index, annual_plot['LEASE_OIL_PROD'] / 1e6, color='#1f77b4', lw=2.5, marker='o', markersize=4)
    axes[0, 0].set_title("Annual Offshore Oil Production (Million Barrels / STB)", fontsize=12, fontweight='bold')
    axes[0, 0].set_ylabel("Million STB")
    axes[0, 0].axvline(peak_oil_year, color='red', linestyle='--', alpha=0.7, label=f'Peak: {peak_oil_year}')
    axes[0, 0].legend()

    # Gas
    axes[0, 1].plot(annual_plot.index, annual_plot['TOTAL_GAS_PROD'] / 1e6, color='#ff7f0e', lw=2.5, marker='s', markersize=4)
    axes[0, 1].set_title("Annual Offshore Gas Production (Million MCF)", fontsize=12, fontweight='bold')
    axes[0, 1].set_ylabel("Million MCF")
    axes[0, 1].axvline(peak_gas_year, color='red', linestyle='--', alpha=0.7, label=f'Peak: {peak_gas_year}')
    axes[0, 1].legend()

    # Produced Water
    axes[1, 0].plot(annual_plot.index, annual_plot['LEASE_WTR_PROD'] / 1e6, color='#2ca02c', lw=2.5, marker='^', markersize=4)
    axes[1, 0].set_title("Annual Produced Water (Million Barrels)", fontsize=12, fontweight='bold')
    axes[1, 0].set_ylabel("Million BBL")
    axes[1, 0].set_xlabel("Year")

    # Condensate
    axes[1, 1].plot(annual_plot.index, annual_plot['LEASE_CONDN_PROD'] / 1e6, color='#d62728', lw=2.5, marker='d', markersize=4)
    axes[1, 1].set_title("Annual Lease Condensate Production (Million Barrels)", fontsize=12, fontweight='bold')
    axes[1, 1].set_ylabel("Million BBL")
    axes[1, 1].set_xlabel("Year")

    plt.tight_layout()
    chart1_path = os.path.join(reports_fig_dir, "01_annual_production_trends.png")
    fig.savefig(chart1_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart1_path}")

    # Plot 2: Active Leases & Producing Completions vs Oil Production (Logistics Demand Drivers)
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax2 = ax1.twinx()

    p1 = ax1.bar(annual_plot.index - 0.2, annual_plot['ACTIVE_LEASES'], width=0.4, color='#7f7f7f', alpha=0.6, label='Active Leases')
    p2 = ax2.plot(annual_plot.index, annual_plot['LEASE_OIL_PROD'] / 1e6, color='#d62728', lw=2.8, marker='o', label='Oil Production (Million STB)')

    ax1.set_xlabel("Year", fontsize=11, fontweight='bold')
    ax1.set_ylabel("Number of Active Producing Leases", fontsize=11, color='#444444')
    ax2.set_ylabel("Total Oil Production (Million STB)", fontsize=11, color='#d62728')
    ax1.set_title("Offshore Facility Activity vs. Oil Production (Logistics Demand Footprint)", fontsize=13, fontweight='bold')

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

    plt.tight_layout()
    chart2_path = os.path.join(reports_fig_dir, "02_active_leases_vs_production.png")
    fig.savefig(chart2_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart2_path}")

    # Plot 3: Distribution & Outliers (Boxplots for active production rows)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    active_oil = df[df['LEASE_OIL_PROD'] > 0]['LEASE_OIL_PROD']
    active_gas = df[df['TOTAL_GAS_PROD'] > 0]['TOTAL_GAS_PROD']
    active_wtr = df[df['LEASE_WTR_PROD'] > 0]['LEASE_WTR_PROD']

    # Log-transformed boxplots to clearly display extreme positive skewness / megastructures
    sns.boxplot(y=np.log10(active_oil), ax=axes[0], color='#a1c9f4')
    axes[0].set_title("Monthly Oil Production (Active)\nlog10(STB)", fontsize=11, fontweight='bold')
    axes[0].set_ylabel("log10(BBL)")

    sns.boxplot(y=np.log10(active_gas), ax=axes[1], color='#ffb482')
    axes[1].set_title("Monthly Total Gas Production (Active)\nlog10(MCF)", fontsize=11, fontweight='bold')
    axes[1].set_ylabel("log10(MCF)")

    sns.boxplot(y=np.log10(active_wtr), ax=axes[2], color='#8de5a1')
    axes[2].set_title("Monthly Produced Water (Active)\nlog10(BBL)", fontsize=11, fontweight='bold')
    axes[2].set_ylabel("log10(BBL)")

    plt.tight_layout()
    chart3_path = os.path.join(reports_fig_dir, "03_production_distribution_log_boxplots.png")
    fig.savefig(chart3_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart3_path}")

    # Plot 4: Top 10 Oil Leases Cumulative Production (Bar Chart)
    fig, ax = plt.subplots(figsize=(12, 6))
    top10_plot = top10_oil_leases['CUM_OIL_STB'] / 1e6
    y_pos = np.arange(len(top10_plot))

    bars = ax.barh(y_pos, top10_plot, color='#2b5c8f')
    ax.set_yticks(y_pos)
    ax.set_yticklabels(top10_plot.index, fontsize=10, fontweight='bold')
    ax.invert_yaxis()
    ax.set_xlabel("Cumulative Oil Production (Million STB)", fontsize=11, fontweight='bold')
    ax.set_title("Top 10 High-Yield Offshore Leases (Key Logistics Demand Centers)", fontsize=13, fontweight='bold')

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 1.5, bar.get_y() + bar.get_height()/2, f"{w:.1f}M", va='center', fontsize=9, fontweight='bold')

    plt.tight_layout()
    chart4_path = os.path.join(reports_fig_dir, "04_top10_oil_producing_leases.png")
    fig.savefig(chart4_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart4_path}")

    # 9. Save Summary Results as JSON & CSV
    summary_metrics = {
        "dataset_name": "mv_productiondata.txt",
        "total_records": record_count,
        "total_columns": len(df.columns),
        "columns": list(df.columns),
        "unique_leases": int(df['LEASE_NUMBER'].nunique()),
        "year_range": [int(year_min), int(year_max)],
        "missing_records_lease_number": int(missing_counts['LEASE_NUMBER']),
        "exact_duplicates": int(exact_duplicates),
        "business_key_duplicates": int(key_dups),
        "peak_oil_year": int(peak_oil_year),
        "peak_oil_volume_stb": float(annual.loc[peak_oil_year, 'LEASE_OIL_PROD']),
        "peak_gas_year": int(peak_gas_year),
        "peak_gas_volume_mcf": float(annual.loc[peak_gas_year, 'TOTAL_GAS_PROD']),
        "zero_hydrocarbon_records": int(all_zero_mask.sum()),
        "zero_hydrocarbon_pct": round(float(all_zero_mask.sum() / record_count * 100), 2),
        "top_oil_lease": str(top10_oil_leases.index[0]),
        "top_oil_lease_cum_stb": float(top10_oil_leases.iloc[0]['CUM_OIL_STB'])
    }

    with open(os.path.join(reports_dir, "eda_boem_production_metrics.json"), "w") as f:
        json.dump(summary_metrics, f, indent=2)

    top10_oil_leases.to_csv(os.path.join(reports_dir, "top10_oil_producing_leases.csv"))
    annual.to_csv(os.path.join(reports_dir, "annual_production_summary.csv"))
    print("\nSummary metrics and tables successfully saved to reports/")
    print("=" * 70)
    print("EDA EXECUTION FINISHED SUCCESSFULLY.")
    print("=" * 70)

if __name__ == "__main__":
    main()
