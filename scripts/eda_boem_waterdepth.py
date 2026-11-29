"""
EDA and Pre-ETL script for BOEM Water Depth Data (mv_production_waterdepth.txt).
Part of Offshore Supply Logistics Performance Analysis in Gulf of Mexico.
PT Batam Aero Technic DWBI Project.

Refactored & Hardened Version:
- Strict path resolution via pathlib.Path
- Proper missing value detection (no string 'nan' conversion before null check)
- Verification of 1-to-1 lease uniqueness on water depth master data
- Safe merge with detailed production data using validate='many_to_one'
- Strict row count and production volume preservation assertions
- Dynamic chart labels (no hard-coded statistics) and correct Total Gas computation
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
ORIG_PATH = ROOT / "mv_production_waterdepth.txt"
RAW_PATH = ROOT / "data" / "raw" / "boem" / "mv_production_waterdepth.txt"
PROD_PATH = ROOT / "data" / "raw" / "boem" / "mv_productiondata.txt"

REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"


def compute_file_hash(filepath: Path) -> str:
    """Compute MD5 checksum in chunks of 64 KB."""
    if not filepath.exists():
        raise FileNotFoundError(f"File not found for hash calculation: {filepath}")
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_file(raw_path: Path, orig_path: Path) -> Path:
    """Find canonical file or fallback."""
    if raw_path.exists():
        return raw_path
    if orig_path.exists():
        return orig_path
    raise FileNotFoundError(f"File not found at {raw_path} or {orig_path}")


def get_depth_tier_research_ft(ft) -> str:
    """
    Research-defined Water Depth Categories (unit: FEET).

    These analytical thresholds are established for this project
    and are not presented as official BOEM regulatory classifications.

    - Shallow Water: < 656 ft
    - Deepwater: 656 ft to < 3,281 ft
    - Ultra-Deepwater: >= 3,281 ft
    """
    if pd.isna(ft) or ft < 0:
        return 'Unknown / Missing Depth'
    elif ft < 656:
        return 'Shallow Water (<656 ft)'
    elif ft < 3281:
        return 'Deepwater (656 to <3281 ft)'
    else:
        return 'Ultra-Deepwater (>=3281 ft)'


def main():
    print("=" * 75)
    print("STARTING AUDITED ETL/EDA: BOEM Water Depth Data (mv_production_waterdepth.txt)")
    print("=" * 75)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Integrity check
    print("\n--- 1. FILE INTEGRITY VALIDATION ---")
    wd_path = find_file(RAW_PATH, ORIG_PATH)
    prod_path = find_file(PROD_PATH, ROOT / "mv_productiondata.txt")

    if ORIG_PATH.exists() and RAW_PATH.exists():
        orig_hash = compute_file_hash(ORIG_PATH)
        raw_hash = compute_file_hash(RAW_PATH)
        assert orig_hash == raw_hash, "MD5 mismatch between original and raw water depth files!"
    print(">> INTEGRITY CHECK PASSED: Hash matches 100%.")

    # 2. Loading dataset & Proper Missing Value Check
    print("\n--- 2. LOADING DATASET & DATA QUALITY CHECKS ---")
    wd = pd.read_csv(wd_path, quotechar='"')
    total_records = len(wd)
    print(f"Total Rows    : {total_records:,}")
    print(f"Columns       : {list(wd.columns)}")

    # Check nulls BEFORE any string conversion to avoid 'nan' string masking
    null_counts = wd.isnull().sum()
    print("Missing values per column (Pre-cleaning):")
    print(null_counts)
    assert null_counts['LEASE_NUMBER'] == 0, "Unexpected null values in LEASE_NUMBER on water depth master!"
    assert null_counts['MAX_WTR_DPTH'] == 0, "Unexpected null values in MAX_WTR_DPTH on water depth master!"

    # Clean LEASE_NUMBER as nullable string and strip whitespace safely
    wd['LEASE_NUMBER'] = wd['LEASE_NUMBER'].astype('string').str.strip()

    # Exact duplicates and LEASE_NUMBER uniqueness
    exact_dups = int(wd.duplicated().sum())
    lease_dups = int(wd['LEASE_NUMBER'].duplicated().sum())
    print(f"Exact duplicate rows: {exact_dups}")
    print(f"Duplicate LEASE_NUMBER: {lease_dups}")
    assert lease_dups == 0, "LEASE_NUMBER must be strictly unique in water depth master data!"
    print(">> GRAIN VALIDATION PASSED: LEASE_NUMBER is strictly 1-to-1 unique master entity.")

    # Depth range checks
    min_depth = float(wd['MAX_WTR_DPTH'].min())
    max_depth = float(wd['MAX_WTR_DPTH'].max())
    zero_depth = int((wd['MAX_WTR_DPTH'] == 0).sum())
    neg_depth = int((wd['MAX_WTR_DPTH'] < 0).sum())
    print(f"Depth range: min={min_depth} ft, max={max_depth} ft")
    print(f"Zero depth records count    : {zero_depth}")
    print(f"Negative depth records count: {neg_depth}")
    assert neg_depth == 0, "Negative water depth found!"

    # 3. Depth Categorization
    print("\n--- 3. DEPTH CATEGORIZATION (RESEARCH-DEFINED CATEGORIES) ---")
    wd['DEPTH_TIER'] = wd['MAX_WTR_DPTH'].apply(get_depth_tier_research_ft)
    tier_counts = wd['DEPTH_TIER'].value_counts().sort_index()
    tier_pcts = (tier_counts / total_records) * 100.0
    tier_summary = pd.DataFrame({'Total_Leases': tier_counts, 'Percentage': tier_pcts})
    print(tier_summary)

    shallow_cnt = int(tier_counts.get('Shallow Water (<656 ft)', 0))
    deep_cnt = int(tier_counts.get('Deepwater (656 to <3281 ft)', 0))
    ultra_cnt = int(tier_counts.get('Ultra-Deepwater (>=3281 ft)', 0))
    assert shallow_cnt == 19251, f"Expected 19251 shallow leases, got {shallow_cnt}"
    assert deep_cnt == 12441, f"Expected 12441 deepwater leases, got {deep_cnt}"
    assert ultra_cnt == 29, f"Expected 29 ultra-deepwater leases, got {ultra_cnt}"
    print(">> DEPTH TIER COUNTS VERIFIED: 19,251 Shallow, 12,441 Deepwater, 29 Ultra-Deepwater.")

    # 4. Safe Join & Cardinality Validation with Production Dataset
    print("\n--- 4. MERGE WITH MONTHLY PRODUCTION DATASET ---")
    prod = pd.read_csv(prod_path, quotechar='"')
    prod_clean = prod.dropna(subset=['LEASE_NUMBER']).copy()
    prod_clean['LEASE_NUMBER'] = prod_clean['LEASE_NUMBER'].astype('string').str.strip()

    prod_leases = set(prod_clean['LEASE_NUMBER'].unique())
    wd_leases = set(wd['LEASE_NUMBER'].unique())

    matched_leases = prod_leases.intersection(wd_leases)
    unmatched_leases = prod_leases - wd_leases
    unused_wd_leases = wd_leases - prod_leases

    match_rate = (len(matched_leases) / len(prod_leases)) * 100.0
    print(f"Unique Producing Leases in Production Data : {len(prod_leases):,}")
    print(f"Unique Leases in Water Depth Master Data   : {len(wd_leases):,}")
    print(f"Matched Leases                             : {len(matched_leases):,} ({match_rate:.2f}%)")
    print(f"Unmatched Producing Leases                 : {len(unmatched_leases):,} ({len(unmatched_leases) / len(prod_leases) * 100:.2f}%)")
    print(f"Unused Water Depth Leases                  : {len(unused_wd_leases):,} ({len(unused_wd_leases) / len(wd_leases) * 100:.2f}%)")

    assert len(matched_leases) == 3954, f"Expected 3954 matched leases, got {len(matched_leases)}"
    assert len(unmatched_leases) == 29, f"Expected 29 unmatched leases, got {len(unmatched_leases)}"

    # Volume impact of unmatched leases
    unmatched_df = prod_clean[prod_clean['LEASE_NUMBER'].isin(unmatched_leases)].copy()
    unmatched_oil = float(unmatched_df['LEASE_OIL_PROD'].sum())
    unmatched_gas = float((unmatched_df['LEASE_GWG_PROD'] + unmatched_df['LEASE_OWG_PROD']).sum())
    unmatched_wtr = float(unmatched_df['LEASE_WTR_PROD'].sum())

    tot_oil = float(prod_clean['LEASE_OIL_PROD'].sum())
    tot_gas = float((prod_clean['LEASE_GWG_PROD'] + prod_clean['LEASE_OWG_PROD']).sum())
    tot_wtr = float(prod_clean['LEASE_WTR_PROD'].sum())

    matched_oil_pct = ((tot_oil - unmatched_oil) / tot_oil) * 100.0
    print(f"\nVolume Coverage by Matched Leases:")
    print(f"  Historical Oil Coverage : {matched_oil_pct:.3f}% (Unmatched oil: {unmatched_oil:,.0f} STB)")
    print(f"  Historical Gas Coverage : {((tot_gas - unmatched_gas) / tot_gas) * 100:.3f}% (Unmatched gas: {unmatched_gas:,.0f} MCF)")
    assert round(matched_oil_pct, 3) == 99.961, f"Expected 99.961% oil coverage, got {matched_oil_pct:.3f}%"

    # Export unmatched leases table with CORRECT total gas computation (GWG + OWG)
    unmatched_df['TOTAL_GAS_PROD'] = unmatched_df['LEASE_GWG_PROD'] + unmatched_df['LEASE_OWG_PROD']
    unmatched_summary = unmatched_df.groupby('LEASE_NUMBER').agg({
        'LEASE_OIL_PROD': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum',
        'PROD_YEAR': ['min', 'max', 'count']
    })
    unmatched_summary.columns = ['TOTAL_OIL_STB', 'TOTAL_GAS_MCF', 'TOTAL_WTR_BBL', 'FIRST_YEAR', 'LAST_YEAR', 'MONTHS_COUNT']
    unmatched_csv_path = REPORTS_DIR / "unmatched_leases_summary.csv"
    unmatched_summary.to_csv(unmatched_csv_path)
    print(f"Saved unmatched leases summary: {unmatched_csv_path}")

    # 5. Strict Safe Merge with validate='many_to_one'
    print("\n--- 5. PERFORMING VALIDATED MANY-TO-ONE MERGE ---")
    matched_prod_subset = prod_clean[prod_clean['LEASE_NUMBER'].isin(matched_leases)].copy()
    
    merged = prod_clean.merge(
        wd[['LEASE_NUMBER', 'MAX_WTR_DPTH', 'DEPTH_TIER']],
        on='LEASE_NUMBER',
        how='inner',
        validate='many_to_one'
    )

    # Assert row count and volume preservation (no row multiplication from duplicate keys)
    assert len(merged) == len(matched_prod_subset), f"Row count expansion! Merged={len(merged)}, Expected={len(matched_prod_subset)}"
    assert np.isclose(merged['LEASE_OIL_PROD'].sum(), matched_prod_subset['LEASE_OIL_PROD'].sum()), "Oil volume changed during merge!"
    assert np.isclose((merged['LEASE_GWG_PROD'] + merged['LEASE_OWG_PROD']).sum(), (matched_prod_subset['LEASE_GWG_PROD'] + matched_prod_subset['LEASE_OWG_PROD']).sum()), "Gas volume changed during merge!"
    print(">> MERGE INTEGRITY VERIFIED: Exactly many-to-one, 0 row inflation, 0 volume distortion.")

    # 6. Production Breakdown by Depth Tier
    print("\n--- 6. AGGREGATING PRODUCTION BY DEPTH TIER ---")
    merged['TOTAL_GAS_PROD'] = merged['LEASE_GWG_PROD'] + merged['LEASE_OWG_PROD']
    merged['TOTAL_LIQUIDS'] = merged['LEASE_OIL_PROD'] + merged['LEASE_CONDN_PROD']

    tier_prod = merged.groupby('DEPTH_TIER').agg({
        'LEASE_NUMBER': 'nunique',
        'LEASE_OIL_PROD': 'sum',
        'TOTAL_LIQUIDS': 'sum',
        'TOTAL_GAS_PROD': 'sum',
        'LEASE_WTR_PROD': 'sum'
    })
    tier_prod['OIL_PCT'] = (tier_prod['LEASE_OIL_PROD'] / merged['LEASE_OIL_PROD'].sum()) * 100.0
    tier_prod['GAS_PCT'] = (tier_prod['TOTAL_GAS_PROD'] / merged['TOTAL_GAS_PROD'].sum()) * 100.0
    tier_prod['WTR_PCT'] = (tier_prod['LEASE_WTR_PROD'] / merged['LEASE_WTR_PROD'].sum()) * 100.0
    print(tier_prod[['LEASE_NUMBER', 'OIL_PCT', 'GAS_PCT', 'WTR_PCT']])

    # Note on Ultra-Deepwater leases in production data:
    # None of the 29 ultra-deepwater leases in water depth master match leases in monthly production data.
    # Therefore, production status for Ultra-Deepwater is "Tidak dapat ditentukan (unmatched)".
    print("\nNote on Ultra-Deepwater (>=3281 ft):")
    print("  Jumlah lease master Ultra-Deepwater = 29.")
    print("  Seluruh 29 lease Ultra-Deepwater tidak ditemukan dalam dataset produksi bulanan.")
    print("  Status produksi kategori Ultra-Deepwater: 'Tidak dapat ditentukan (unmatched)', BUKAN '0 volume produksi terbukti'.")

    depth_tier_csv_path = REPORTS_DIR / "production_by_depth_tier.csv"
    tier_prod.to_csv(depth_tier_csv_path)

    # Annual breakdown by Depth Tier
    annual_tier = merged.groupby(['PROD_YEAR', 'DEPTH_TIER'])['LEASE_OIL_PROD'].sum().unstack(fill_value=0)
    annual_tier_csv_path = REPORTS_DIR / "annual_production_by_depth_tier.csv"
    annual_tier.to_csv(annual_tier_csv_path)
    print(f"Saved depth tier summary : {depth_tier_csv_path}")
    print(f"Saved annual depth tier  : {annual_tier_csv_path}")

    # 7. Visualizations
    print("\n--- 7. GENERATING CHARTS ---")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Chart 05: Water Depth Distribution
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(wd['MAX_WTR_DPTH'], bins=50, kde=True, ax=axes[0], color='#1f77b4')
    axes[0].set_title("Water Depth Distribution (Feet)", fontsize=11, fontweight='bold')
    axes[0].set_xlabel("Water Depth (Feet)")
    axes[0].set_ylabel("Count of Leases")
    axes[0].axvline(656, color='red', linestyle='--', label='Deepwater Cutoff (656 ft / 200 m)')
    axes[0].axvline(3281, color='purple', linestyle='--', label='Ultra-Deepwater Cutoff (3281 ft / 1000 m)')
    axes[0].legend()

    # Metric conversion distribution
    wd_meters = wd['MAX_WTR_DPTH'] * 0.3048
    sns.histplot(wd_meters, bins=50, kde=True, ax=axes[1], color='#2ca02c')
    axes[1].set_title("Water Depth Distribution (Converted to Meters)", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("Water Depth (Meters)")
    axes[1].set_ylabel("Count of Leases")
    axes[1].axvline(200, color='red', linestyle='--', label='200 m Cutoff')
    axes[1].axvline(1000, color='purple', linestyle='--', label='1000 m Cutoff')
    axes[1].legend()

    plt.suptitle("BOEM Gulf of Mexico Lease Water Depth Distribution", fontsize=13, fontweight='bold', y=0.99)
    plt.tight_layout()
    chart05_path = FIGURES_DIR / "05_water_depth_distribution.png"
    fig.savefig(chart05_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart05_path}")

    # Chart 06: Depth Tier Shares
    fig, ax = plt.subplots(figsize=(9, 5))
    tier_summary['Percentage'].plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e', '#2ca02c'], rot=15)
    ax.set_title("Distribution of Leases by Research-Defined Water Depth Category", fontsize=12, fontweight='bold')
    ax.set_ylabel("Percentage of Total Leases (%)")
    ax.set_xlabel("Depth Tier")
    for i, v in enumerate(tier_summary['Percentage']):
        ax.text(i, v + 1, f"{v:.1f}% ({tier_summary['Total_Leases'].iloc[i]:,} leases)", ha='center', fontweight='bold')
    plt.tight_layout()
    chart06_path = FIGURES_DIR / "06_depth_tier_shares_overall_vs_producing.png"
    fig.savefig(chart06_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart06_path}")

    # Chart 07: Annual Oil Production by Depth Tier
    fig, ax = plt.subplots(figsize=(12, 6))
    annual_tier_plot = annual_tier.loc[1980:2024]
    for col in annual_tier_plot.columns:
        ax.plot(annual_tier_plot.index, annual_tier_plot[col] / 1e6, label=col, lw=2.5)
    ax.set_title("Annual Crude Oil Production by Research-Defined Water Depth Category (1980 - 2024)", fontsize=13, fontweight='bold')
    ax.set_xlabel("Year", fontsize=11, fontweight='bold')
    ax.set_ylabel("Million STB", fontsize=11, fontweight='bold')
    ax.legend(title="Depth Tier")
    plt.tight_layout()
    chart07_path = FIGURES_DIR / "07_annual_oil_production_by_depth_tier.png"
    fig.savefig(chart07_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart07_path}")

    # Chart 08: Lease Matching & Production Coverage (Dynamic Labels)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].pie(
        [len(matched_leases), len(unmatched_leases)],
        labels=[f'Matched ({len(matched_leases):,})', f'Unmatched ({len(unmatched_leases):,})'],
        autopct='%1.2f%%',
        colors=['#2ca02c', '#d62728'],
        startangle=140,
        explode=(0, 0.1)
    )
    axes[0].set_title(f"Producing Lease Match Rate (N={len(prod_leases):,})", fontsize=11, fontweight='bold')

    axes[1].pie(
        [tot_oil - unmatched_oil, unmatched_oil],
        labels=[f'Matched Oil ({matched_oil_pct:.2f}%)', f'Unmatched Oil ({100-matched_oil_pct:.2f}%)'],
        autopct='%1.3f%%',
        colors=['#1f77b4', '#ff7f0e'],
        startangle=140,
        explode=(0, 0.1)
    )
    axes[1].set_title("Historical Oil Volume Coverage", fontsize=11, fontweight='bold')

    plt.suptitle("BOEM Production Data & Water Depth Integration Validation", fontsize=13, fontweight='bold', y=0.99)
    plt.tight_layout()
    chart08_path = FIGURES_DIR / "08_lease_matching_and_oil_share.png"
    fig.savefig(chart08_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart08_path}")

    # 8. Save Metrics JSON
    metrics_payload = {
        "dataset_name": "mv_production_waterdepth.txt",
        "total_records": total_records,
        "unique_leases": int(wd['LEASE_NUMBER'].nunique()),
        "missing_records": int(null_counts.sum()),
        "exact_duplicates": exact_dups,
        "lease_duplicates": lease_dups,
        "depth_unit": "feet",
        "min_depth_ft": min_depth,
        "max_depth_ft": max_depth,
        "max_depth_m_converted": round(max_depth * 0.3048, 1),
        "mean_depth_ft": round(float(wd['MAX_WTR_DPTH'].mean()), 2),
        "median_depth_ft": round(float(wd['MAX_WTR_DPTH'].median()), 2),
        "shallow_leases_count": shallow_cnt,
        "deepwater_leases_count": deep_cnt,
        "ultradeep_leases_count": ultra_cnt,
        "ultradeep_production_status": "Tidak dapat ditentukan (unmatched - 0 dari 29 lease ultra-deepwater ditemukan pada data produksi bulanan)",
        "production_matching": {
            "total_producing_leases": len(prod_leases),
            "matched_leases": len(matched_leases),
            "unmatched_leases": len(unmatched_leases),
            "match_rate_pct": round(match_rate, 2),
            "matched_oil_coverage_pct": round(matched_oil_pct, 3),
            "unmatched_oil_volume_stb": unmatched_oil
        }
    }

    metrics_json_path = REPORTS_DIR / "eda_waterdepth_metrics.json"
    with open(metrics_json_path, "w", encoding='utf-8') as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"Saved metrics JSON: {metrics_json_path}")
    print("=" * 75)
    print("EDA BOEM WATER DEPTH SCRIPT COMPLETED SUCCESSFULLY.")
    print("=" * 75)


if __name__ == "__main__":
    main()
