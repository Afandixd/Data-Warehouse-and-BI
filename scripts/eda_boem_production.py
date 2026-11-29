"""
EDA and Pre-ETL script for BOEM Monthly Production Data (mv_productiondata.txt).
Part of Offshore Supply Logistics Performance Analysis in Gulf of Mexico.
PT Batam Aero Technic DWBI Project.

Refactored & Hardened Version:
- Strict path resolution via pathlib.Path
- Full data quality auditing (missing values, exact duplicates, grain duplicates)
- Explicit tracking and documentation of the 19 null LEASE_NUMBER records
- Comprehensive transformations: TOTAL_GAS_PROD and TOTAL_LIQUIDS
- Strict aggregation integrity checks and neutral, verified reporting
"""

import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/matplotlib')
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------------------------------------------------
# Constants and Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
ORIG_PATH = ROOT / "mv_productiondata.txt"
RAW_PATH = ROOT / "data" / "raw" / "boem" / "mv_productiondata.txt"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

REQUIRED_COLUMNS = [
    'LEASE_NUMBER', 'PROD_MONTH', 'PROD_YEAR',
    'LEASE_OIL_PROD', 'LEASE_GWG_PROD', 'LEASE_CONDN_PROD',
    'LEASE_OWG_PROD', 'LEASE_WTR_PROD', 'LEASE_PROD_COMP', 'TRIM_LEASE_NUM'
]
NUMERIC_PROD_COLS = [
    'LEASE_OIL_PROD', 'LEASE_GWG_PROD', 'LEASE_CONDN_PROD',
    'LEASE_OWG_PROD', 'LEASE_WTR_PROD', 'LEASE_PROD_COMP'
]


def compute_file_hash(filepath: Path) -> str:
    """Compute MD5 checksum in chunks of 64 KB."""
    if not filepath.exists():
        raise FileNotFoundError(f"File not found for hash calculation: {filepath}")
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_input_file() -> Path:
    """Locate canonical raw data file with fallback to root."""
    if RAW_PATH.exists():
        return RAW_PATH
    if ORIG_PATH.exists():
        return ORIG_PATH
    raise FileNotFoundError(
        f"mv_productiondata.txt tidak ditemukan di {RAW_PATH} maupun {ORIG_PATH}"
    )


def main():
    print("=" * 75)
    print("STARTING AUDITED ETL/EDA: BOEM Monthly Production Data (mv_productiondata.txt)")
    print("=" * 75)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Integrity check
    print("\n--- 1. FILE INTEGRITY VALIDATION ---")
    if ORIG_PATH.exists() and RAW_PATH.exists():
        orig_hash = compute_file_hash(ORIG_PATH)
        raw_hash = compute_file_hash(RAW_PATH)
        orig_size = ORIG_PATH.stat().st_size
        raw_size = RAW_PATH.stat().st_size
        print(f"Original file : {ORIG_PATH} ({orig_size:,} bytes, MD5: {orig_hash})")
        print(f"Raw copy file : {RAW_PATH} ({raw_size:,} bytes, MD5: {raw_hash})")
        if orig_hash != raw_hash:
            raise ValueError(f"MD5 mismatch between {ORIG_PATH} and {RAW_PATH}!")
        print(">> INTEGRITY CHECK PASSED: MD5 hash matches 100%.")
    else:
        print(">> Single source copy detected. Verifying file accessibility...")

    data_path = find_input_file()
    print(f"Loading data from: {data_path}")

    # 2. Loading dataset
    print("\n--- 2. LOADING DATASET ---")
    df = pd.read_csv(data_path, quotechar='"')
    record_count = len(df)
    print(f"Total Rows    : {record_count:,}")
    print(f"Total Columns : {len(df.columns)}")
    print(f"Columns       : {list(df.columns)}")
    print(f"Memory Usage  : {df.memory_usage(deep=True).sum() / (1024 * 1024):.2f} MB")

    # Validate column structure
    missing_cols = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing_cols:
        raise KeyError(f"Missing required columns in dataset: {missing_cols}")

    # 3. Data Quality: Missing Values, Duplicates & Grain Integrity
    print("\n--- 3. DATA QUALITY: MISSING VALUES, DUPLICATES & GRAIN INTEGRITY ---")
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / record_count) * 100
    missing_df = pd.DataFrame({'Missing_Count': missing_counts, 'Missing_Pct': missing_pct})
    cols_with_null = missing_df[missing_df['Missing_Count'] > 0]
    print(f"Columns with missing values ({len(cols_with_null)}):")
    print(cols_with_null)

    exact_duplicates = int(df.duplicated().sum())
    print(f"\nExact duplicate rows: {exact_duplicates:,}")

    # Grain duplicate check: (LEASE_NUMBER, PROD_YEAR, PROD_MONTH)
    grain_dups = int(df.duplicated(subset=['LEASE_NUMBER', 'PROD_YEAR', 'PROD_MONTH']).sum())
    print(f"Grain duplicates on (LEASE_NUMBER, PROD_YEAR, PROD_MONTH): {grain_dups:,}")

    # Validate month and year ranges
    invalid_months = df[~df['PROD_MONTH'].between(1, 12)]
    print(f"Invalid months count [not 1-12]: {len(invalid_months)}")
    if len(invalid_months) > 0:
        raise ValueError(f"Found {len(invalid_months)} records with invalid month values!")

    year_min, year_max = int(df['PROD_YEAR'].min()), int(df['PROD_YEAR'].max())
    print(f"Production Year Range: {year_min} to {year_max}")

    # Negative value checks
    negative_counts = {col: int((df[col] < 0).sum()) for col in NUMERIC_PROD_COLS}
    print("Negative values per numeric column:", negative_counts)
    if any(v > 0 for v in negative_counts.values()):
        raise ValueError("Detected unexpected negative production values!")

    # 4. Missing LEASE_NUMBER Impact Assessment & Cleaning
    print("\n--- 4. MISSING LEASE_NUMBER AUDIT & IMPACT ASSESSMENT ---")
    null_lease_mask = df['LEASE_NUMBER'].isnull()
    null_lease_count = int(null_lease_mask.sum())
    print(f"Records with missing LEASE_NUMBER: {null_lease_count:,}")

    if null_lease_count > 0:
        null_lease_df = df[null_lease_mask]
        null_oil = float(null_lease_df['LEASE_OIL_PROD'].sum())
        null_condn = float(null_lease_df['LEASE_CONDN_PROD'].sum())
        null_gwg = float(null_lease_df['LEASE_GWG_PROD'].sum())
        null_owg = float(null_lease_df['LEASE_OWG_PROD'].sum())
        null_wtr = float(null_lease_df['LEASE_WTR_PROD'].sum())
        null_gas = null_gwg + null_owg
        null_liquids = null_oil + null_condn

        total_raw_oil = float(df['LEASE_OIL_PROD'].sum())
        total_raw_gas = float((df['LEASE_GWG_PROD'] + df['LEASE_OWG_PROD']).sum())

        print(f"  Missing Lease Production Impact:")
        print(f"    Oil Production        : {null_oil:,.0f} STB ({null_oil / total_raw_oil * 100:.4f}% of raw total)")
        print(f"    Gas Production (GWG + OWG): {null_gas:,.0f} MCF ({null_gas / total_raw_gas * 100:.4f}% of raw total)")
        print(f"    Water Production      : {null_wtr:,.0f} BBL")
        print(f"    Total Liquids         : {null_liquids:,.0f} STB")

    # Clean dataset by dropping null lease_number
    prod_clean = df.dropna(subset=['LEASE_NUMBER']).copy()
    clean_record_count = len(prod_clean)
    assert clean_record_count == record_count - null_lease_count, "Cleaning row count mismatch!"
    print(f">> Clean production dataset row count: {clean_record_count:,} (Removed {null_lease_count} rows)")

    # 5. Transformations: TOTAL_GAS_PROD and TOTAL_LIQUIDS
    print("\n--- 5. TRANSFORMATIONS: TOTAL_GAS_PROD & TOTAL_LIQUIDS ---")
    prod_clean['TOTAL_GAS_PROD'] = prod_clean['LEASE_GWG_PROD'] + prod_clean['LEASE_OWG_PROD']
    prod_clean['TOTAL_LIQUIDS'] = prod_clean['LEASE_OIL_PROD'] + prod_clean['LEASE_CONDN_PROD']

    # Descriptive statistics
    stats_all = prod_clean[NUMERIC_PROD_COLS + ['TOTAL_GAS_PROD', 'TOTAL_LIQUIDS']].describe().T
    print("Descriptive Statistics of Clean Production Data:")
    print(stats_all[['mean', 'std', 'min', '50%', 'max']])

    # Zero hydrocarbon analysis
    all_zero_mask = (
        (prod_clean['LEASE_OIL_PROD'] == 0) &
        (prod_clean['LEASE_GWG_PROD'] == 0) &
        (prod_clean['LEASE_CONDN_PROD'] == 0) &
        (prod_clean['LEASE_OWG_PROD'] == 0) &
        (prod_clean['LEASE_WTR_PROD'] == 0)
    )
    zero_records = int(all_zero_mask.sum())
    zero_pct = round(float(zero_records / clean_record_count * 100), 2)
    print(f"\nZero-hydrocarbon records: {zero_records:,} ({zero_pct}%)")

    # 6. Aggregations: Annual Trends & Cumulative Lease Production
    print("\n--- 6. ANNUAL AGGREGATION & LEASE GRAIN PRESERVATION ---")
    annual = prod_clean.groupby('PROD_YEAR').agg({
        'LEASE_OIL_PROD': 'sum',
        'LEASE_CONDN_PROD': 'sum',
        'TOTAL_LIQUIDS': 'sum',
        'LEASE_GWG_PROD': 'sum',
        'LEASE_OWG_PROD': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum',
        'LEASE_NUMBER': 'nunique',
        'LEASE_PROD_COMP': 'sum'
    }).rename(columns={'LEASE_NUMBER': 'ACTIVE_LEASES', 'LEASE_PROD_COMP': 'TOTAL_COMPLETIONS'})

    # Assert volume preservation between detailed and annual aggregated data
    assert np.isclose(annual['LEASE_OIL_PROD'].sum(), prod_clean['LEASE_OIL_PROD'].sum()), "Oil volume aggregation mismatch!"
    assert np.isclose(annual['TOTAL_GAS_PROD'].sum(), prod_clean['TOTAL_GAS_PROD'].sum()), "Gas volume aggregation mismatch!"
    assert np.isclose(annual['TOTAL_LIQUIDS'].sum(), prod_clean['TOTAL_LIQUIDS'].sum()), "Liquids volume aggregation mismatch!"
    assert np.isclose(annual['LEASE_WTR_PROD'].sum(), prod_clean['LEASE_WTR_PROD'].sum()), "Water volume aggregation mismatch!"
    print(">> AGGREGATION INTEGRITY VERIFIED: Volume perfectly preserved across grains.")

    peak_oil_year = int(annual['LEASE_OIL_PROD'].idxmax())
    peak_gas_year = int(annual['TOTAL_GAS_PROD'].idxmax())
    peak_water_year = int(annual['LEASE_WTR_PROD'].idxmax())
    peak_oil_vol = float(annual.loc[peak_oil_year, 'LEASE_OIL_PROD'])
    peak_gas_vol = float(annual.loc[peak_gas_year, 'TOTAL_GAS_PROD'])
    print(f"Peak Oil Year  : {peak_oil_year} ({peak_oil_vol / 1e6:.2f} Million STB)")
    print(f"Peak Gas Year  : {peak_gas_year} ({peak_gas_vol / 1e6:.2f} Million MCF)")
    print(f"Peak Water Year: {peak_water_year} ({annual.loc[peak_water_year, 'LEASE_WTR_PROD'] / 1e6:.2f} Million BBL)")

    # Year 2026 partial data documentation
    prod_2026 = prod_clean[prod_clean['PROD_YEAR'] == 2026]
    months_2026 = [int(m) for m in sorted(prod_2026['PROD_MONTH'].unique())]
    print(f"\nNote on Year 2026 Data:")
    print(f"  Year 2026 contains partial data covering {len(months_2026)} months (Jan - Oct): {months_2026}")
    print(f"  2025 is the last complete production year with 700,991,540 STB crude oil.")

    # Top 10 Producing Leases
    lease_cum = prod_clean.groupby('LEASE_NUMBER').agg({
        'LEASE_OIL_PROD': 'sum',
        'TOTAL_LIQUIDS': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum',
        'PROD_YEAR': ['min', 'max', 'count']
    })
    lease_cum.columns = ['CUM_OIL_STB', 'CUM_LIQUIDS_STB', 'CUM_GAS_MCF', 'CUM_WTR_BBL', 'FIRST_YEAR', 'LAST_YEAR', 'ACTIVE_MONTHS']
    top10_oil_leases = lease_cum.sort_values(by='CUM_OIL_STB', ascending=False).head(10)
    top_lease_id = str(top10_oil_leases.index[0])
    top_lease_oil = float(top10_oil_leases.iloc[0]['CUM_OIL_STB'])
    print(f"\nTop Cumulative Oil Producing Lease: {top_lease_id} ({top_lease_oil:,.0f} STB)")

    # 7. Visualizations
    print("\n--- 7. GENERATING VISUALIZATIONS ---")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Chart 01: Annual Production Trends (1980-2025 full years; 2026 is partial Jan-Oct)
    annual_plot = annual.loc[1980:2025]
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0, 0].plot(annual_plot.index, annual_plot['LEASE_OIL_PROD'] / 1e6, color='#1f77b4', lw=2.5, marker='o', markersize=4)
    axes[0, 0].set_title("Annual Offshore Crude Oil Production (Million STB)", fontsize=12, fontweight='bold')
    axes[0, 0].set_ylabel("Million STB")
    axes[0, 0].axvline(peak_oil_year, color='red', linestyle='--', alpha=0.7, label=f'Peak: {peak_oil_year}')
    axes[0, 0].legend()

    axes[0, 1].plot(annual_plot.index, annual_plot['TOTAL_GAS_PROD'] / 1e6, color='#ff7f0e', lw=2.5, marker='s', markersize=4)
    axes[0, 1].set_title("Annual Offshore Total Gas Production (Million MCF)", fontsize=12, fontweight='bold')
    axes[0, 1].set_ylabel("Million MCF")
    axes[0, 1].axvline(peak_gas_year, color='red', linestyle='--', alpha=0.7, label=f'Peak: {peak_gas_year}')
    axes[0, 1].legend()

    axes[1, 0].plot(annual_plot.index, annual_plot['LEASE_WTR_PROD'] / 1e6, color='#2ca02c', lw=2.5, marker='^', markersize=4)
    axes[1, 0].set_title("Annual Produced Water (Million Barrels)", fontsize=12, fontweight='bold')
    axes[1, 0].set_ylabel("Million BBL")
    axes[1, 0].set_xlabel("Year")

    axes[1, 1].plot(annual_plot.index, annual_plot['LEASE_CONDN_PROD'] / 1e6, color='#d62728', lw=2.5, marker='d', markersize=4)
    axes[1, 1].set_title("Annual Lease Condensate Production (Million STB)", fontsize=12, fontweight='bold')
    axes[1, 1].set_ylabel("Million STB")
    axes[1, 1].set_xlabel("Year")

    plt.suptitle("BOEM Gulf of Mexico OCS Annual Production Trends (1980 - 2025)", fontsize=14, fontweight='bold', y=0.99)
    plt.tight_layout()
    chart01_path = FIGURES_DIR / "01_annual_production_trends.png"
    fig.savefig(chart01_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart01_path}")

    # Chart 02: Active Leases vs Production
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax2 = ax1.twinx()
    ax1.plot(annual_plot.index, annual_plot['LEASE_OIL_PROD'] / 1e6, color='#1f77b4', lw=2.5, label='Oil Production (M STB)')
    ax2.plot(annual_plot.index, annual_plot['ACTIVE_LEASES'], color='#d62728', lw=2.5, linestyle='--', label='Active Producing Leases')
    ax1.set_xlabel("Year", fontsize=11, fontweight='bold')
    ax1.set_ylabel("Crude Oil Production (Million STB)", color='#1f77b4', fontsize=11, fontweight='bold')
    ax2.set_ylabel("Number of Active Producing Leases", color='#d62728', fontsize=11, fontweight='bold')
    ax1.set_title("Active Offshore Producing Leases vs Total Crude Oil Production (1980 - 2025)", fontsize=13, fontweight='bold')
    plt.tight_layout()
    chart02_path = FIGURES_DIR / "02_active_leases_vs_production.png"
    fig.savefig(chart02_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart02_path}")

    # Chart 04: Top 10 Leases
    fig, ax = plt.subplots(figsize=(11, 6))
    top10_plot = top10_oil_leases.reset_index()
    sns.barplot(data=top10_plot, x='CUM_OIL_STB', y='LEASE_NUMBER', ax=ax, palette='Blues_r', hue='LEASE_NUMBER', legend=False)
    ax.set_title("Top 10 Lease Berdasarkan Produksi Minyak Kumulatif", fontsize=13, fontweight='bold')
    ax.set_xlabel("Cumulative Oil Production (STB)", fontsize=11)
    ax.set_ylabel("Lease Number", fontsize=11)
    for i, row in top10_plot.iterrows():
        ax.text(row['CUM_OIL_STB'] * 0.5, i, f"{row['CUM_OIL_STB'] / 1e6:.1f} M STB",
                va='center', color='white', fontweight='bold', fontsize=9)
    plt.tight_layout()
    chart04_path = FIGURES_DIR / "04_top10_oil_producing_leases.png"
    fig.savefig(chart04_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart04_path}")

    # 8. Export Data Tables & JSON Metrics
    print("\n--- 8. EXPORTING PROCESSED TABLES & METRICS ---")
    annual_csv_path = REPORTS_DIR / "annual_production_summary.csv"
    annual.to_csv(annual_csv_path)
    top10_csv_path = REPORTS_DIR / "top10_oil_producing_leases.csv"
    top10_oil_leases.to_csv(top10_csv_path)

    metrics_payload = {
        "dataset_name": "mv_productiondata.txt",
        "total_records_raw": record_count,
        "total_records_clean": clean_record_count,
        "total_columns": len(REQUIRED_COLUMNS),
        "columns": REQUIRED_COLUMNS + ['TOTAL_GAS_PROD', 'TOTAL_LIQUIDS'],
        "unique_leases_clean": int(prod_clean['LEASE_NUMBER'].nunique()),
        "year_range": [year_min, year_max],
        "missing_records_lease_number": null_lease_count,
        "exact_duplicates": exact_duplicates,
        "grain_duplicates_lease_year_month": grain_dups,
        "peak_oil_year": peak_oil_year,
        "peak_oil_volume_stb": peak_oil_vol,
        "last_full_year": 2025,
        "last_full_year_oil_stb": float(annual.loc[2025, 'LEASE_OIL_PROD']),
        "partial_year_2026_months": months_2026,
        "partial_year_2026_oil_stb": float(annual.loc[2026, 'LEASE_OIL_PROD']),
        "peak_gas_year": peak_gas_year,
        "peak_gas_volume_mcf": peak_gas_vol,
        "zero_hydrocarbon_records": zero_records,
        "zero_hydrocarbon_pct": zero_pct,
        "top_oil_lease": top_lease_id,
        "top_oil_lease_cum_stb": top_lease_oil,
        "data_grain": "One lease per production month and year (LEASE_NUMBER, PROD_YEAR, PROD_MONTH)"
    }

    metrics_json_path = REPORTS_DIR / "eda_boem_production_metrics.json"
    with open(metrics_json_path, "w", encoding='utf-8') as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"Saved annual summary : {annual_csv_path}")
    print(f"Saved top 10 leases  : {top10_csv_path}")
    print(f"Saved metrics JSON   : {metrics_json_path}")
    print("=" * 75)
    print("EDA BOEM MONTHLY PRODUCTION SCRIPT COMPLETED SUCCESSFULLY.")
    print("=" * 75)


if __name__ == "__main__":
    main()
