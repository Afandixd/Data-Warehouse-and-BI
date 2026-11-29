"""
EDA and Pre-ETL script for Processed AIS Dataset (processed_AIS_dataset.csv).
Part of Offshore Supply Logistics Performance Analysis in Gulf of Mexico.
PT Batam Aero Technic DWBI Project.

Refactored & Hardened Version:
- Strict path resolution via pathlib.Path
- Full data quality auditing (missing values, exact duplicates, grain duplicates)
- Explicit movement classification (Moving vs Stopped mutually exclusive and collectively exhaustive)
- Neutral naming for VesselType 31 observations
- Comprehensive validation assertions for all 6 official KPIs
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
ORIG_PATH = ROOT / "processed_AIS_dataset.csv"
RAW_PATH = ROOT / "data" / "raw" / "ais" / "processed_AIS_dataset.csv"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

CLUSTER_ID = 2
MOVING_CATEGORIES = ['Slow', 'Moderate', 'Fast']
STOPPED_CATEGORIES = ['Stopped']
VALID_CATEGORIES = MOVING_CATEGORIES + STOPPED_CATEGORIES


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
    """Locate the canonical AIS raw data file with fallback to root."""
    if RAW_PATH.exists():
        return RAW_PATH
    if ORIG_PATH.exists():
        return ORIG_PATH
    raise FileNotFoundError(
        f"processed_AIS_dataset.csv tidak ditemukan di {RAW_PATH} maupun {ORIG_PATH}"
    )


def main():
    print("=" * 75)
    print("STARTING AUDITED ETL/EDA: AIS Dataset (processed_AIS_dataset.csv)")
    print("=" * 75)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Integrity Check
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

    # 2. Loading Dataset
    print("\n--- 2. LOADING DATASET ---")
    df = pd.read_csv(data_path)
    total_records = len(df)
    total_cols = len(df.columns)
    print(f"Total Rows    : {total_records:,}")
    print(f"Total Columns : {total_cols}")
    print(f"Column Names  : {list(df.columns)}")
    print(f"Memory Usage  : {df.memory_usage(deep=True).sum() / (1024 * 1024):.2f} MB")

    # 3. Data Quality Checks
    print("\n--- 3. DATA QUALITY CHECKS ---")
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / total_records) * 100
    missing_df = pd.DataFrame({'Missing_Count': missing_counts, 'Missing_Pct': missing_pct})
    cols_with_null = missing_df[missing_df['Missing_Count'] > 0]
    print(f"Columns with missing values ({len(cols_with_null)}):")
    print(cols_with_null)

    exact_dups = int(df.duplicated().sum())
    grain_dups = int(df.duplicated(subset=['MMSI', 'BaseDateTime']).sum())
    print(f"\nExact duplicate rows: {exact_dups:,}")
    print(f"Grain duplicates on (MMSI, BaseDateTime): {grain_dups:,}")

    # Range and validity checks
    valid_lat = bool(df['LAT'].between(-90, 90).all())
    valid_lon = bool(df['LON'].between(-180, 180).all())
    valid_sog_neg = int((df['SOG'] < 0).sum())
    extreme_sog = int((df['SOG'] > 40).sum())
    print(f"Valid LAT [-90, 90]: {valid_lat} (min={df['LAT'].min():.4f}, max={df['LAT'].max():.4f})")
    print(f"Valid LON [-180, 180]: {valid_lon} (min={df['LON'].min():.4f}, max={df['LON'].max():.4f})")
    print(f"Negative SOG count : {valid_sog_neg}")
    print(f"SOG > 40 knots     : {extreme_sog:,} ({extreme_sog / total_records * 100:.2f}%)")
    print(f"dist_km range      : {df['dist_km'].min():.2f} to {df['dist_km'].max():.2f} km")
    capped_72h_all = int((np.isclose(df['ETA_hours'], 72.0)).sum())
    print(f"ETA_hours capped at 72h: {capped_72h_all:,} ({capped_72h_all / total_records * 100:.2f}%)")

    # 4. Filter Cluster 2 (Gulf of Mexico Focus)
    print("\n--- 4. CLUSTER 2 SPATIAL FILTER & MOVEMENT CLASSIFICATION ---")
    c2 = df[df['dest_cluster'] == CLUSTER_ID].copy()
    c2_records = len(c2)
    c2_mmsi = int(c2['MMSI'].nunique())
    print(f"Cluster {CLUSTER_ID} Total Observations : {c2_records:,} ({c2_records / total_records * 100:.2f}%)")
    print(f"Cluster {CLUSTER_ID} Unique MMSI         : {c2_mmsi:,}")
    dest_lat_c2 = float(c2['dest_lat'].iloc[0])
    dest_lon_c2 = float(c2['dest_lon'].iloc[0])
    print(f"Cluster {CLUSTER_ID} Center Coordinates  : Lat {dest_lat_c2:.4f}, Lon {dest_lon_c2:.4f}")

    # Explicit Speed_Category classification
    c2_moving = c2[c2['Speed_Category'].isin(MOVING_CATEGORIES)].copy()
    c2_stopped = c2[c2['Speed_Category'].isin(STOPPED_CATEGORIES)].copy()
    c2_unknown = c2[~c2['Speed_Category'].isin(VALID_CATEGORIES)].copy()

    c2_moving_count = len(c2_moving)
    c2_stopped_count = len(c2_stopped)
    c2_unknown_count = len(c2_unknown)

    print(f"\nMovement Breakdown in Cluster {CLUSTER_ID}:")
    print(f"  Moving  (Slow/Moderate/Fast) : {c2_moving_count:,} ({c2_moving_count / c2_records * 100:.2f}%)")
    print(f"  Stopped (Stopped)            : {c2_stopped_count:,} ({c2_stopped_count / c2_records * 100:.2f}%)")
    print(f"  Unknown / Missing Category   : {c2_unknown_count:,} ({c2_unknown_count / c2_records * 100:.2f}%)")

    if c2_unknown_count > 0:
        raise ValueError(f"Found {c2_unknown_count} observations with unexpected Speed_Category!")
    assert c2_moving_count + c2_stopped_count == c2_records, "Moving + Stopped must equal total Cluster 2 records!"

    # VesselType == 31.0 in Cluster 2
    v31_c2 = c2[c2['VesselType'] == 31.0]
    v31_c2_count = len(v31_c2)
    v31_c2_moving = c2[(c2['VesselType'] == 31.0) & (c2['Speed_Category'].isin(MOVING_CATEGORIES))]
    v31_c2_moving_count = len(v31_c2_moving)

    print(f"\nVesselType 31 Observations in Cluster {CLUSTER_ID}:")
    print(f"  Total VesselType 31        : {v31_c2_count:,} ({v31_c2_count / c2_records * 100:.2f}%)")
    print(f"  Moving VesselType 31       : {v31_c2_moving_count:,} ({v31_c2_moving_count / v31_c2_count * 100:.2f}%)")

    # 5. Calculation of the 6 Official KPIs
    print("\n--- 5. FORMULATION OF 6 OFFICIAL OFFSHORE LOGISTICS KPIS ---")
    kpi1 = (c2_moving_count / c2_records) * 100.0
    kpi2 = float(v31_c2_moving['SOG'].mean())
    kpi3 = (c2_stopped_count / c2_records) * 100.0
    kpi4 = float(c2_moving['ETA_hours'].median())
    kpi5 = float(c2['dist_km'].mean())
    kpi6 = (v31_c2_count / c2_records) * 100.0

    kpis = {
        "KPI_1_Fleet_Movement_Activity_Rate_Pct": round(kpi1, 2),
        "KPI_2_Average_Vessel_Operating_Speed_Knots": round(kpi2, 2),
        "KPI_3_Fleet_Stopped_Activity_Ratio_Pct": round(kpi3, 2),
        "KPI_4_Estimated_Transit_Duration_Hours": round(kpi4, 2),
        "KPI_5_Average_Destination_Distance_KM": round(kpi5, 2),
        "KPI_6_Offshore_Logistics_Fleet_Concentration_Pct": round(kpi6, 2),
    }

    # Compatibility aliases are retained for KPI 1-4 only.
    kpis["KPI_1_Moving_Activity_Rate_Pct"] = kpis["KPI_1_Fleet_Movement_Activity_Rate_Pct"]
    kpis["KPI_2_Average_Operational_Transit_Speed_Knots"] = kpis["KPI_2_Average_Vessel_Operating_Speed_Knots"]
    kpis["KPI_3_Stopped_Ping_Ratio_Pct"] = kpis["KPI_3_Fleet_Stopped_Activity_Ratio_Pct"]
    kpis["KPI_4_Median_Estimated_Transit_Duration_Hours"] = kpis["KPI_4_Estimated_Transit_Duration_Hours"]

    for k in sorted(kpis.keys()):
        if not k.startswith("KPI_"):
            continue
        if "Fleet_Movement" in k or "Operating_Speed" in k or "Stopped_Activity" in k or "Transit_Duration" in k or "Destination_Distance" in k or "Concentration" in k:
            print(f"  {k:50s}: {kpis[k]}")

    # Consistency validation
    kpi_sum = round(kpis["KPI_1_Fleet_Movement_Activity_Rate_Pct"] + kpis["KPI_3_Fleet_Stopped_Activity_Ratio_Pct"], 2)
    print(f"\n  >> VALIDATION: KPI 1 + KPI 3 = {kpi_sum}% (Must be 100.0%)")
    assert np.isclose(kpi_sum, 100.0), f"KPI 1 + KPI 3 ({kpi_sum}%) does not sum to 100.0%!"

    # Strict baseline assertion checks
    assert c2_records == 434111, f"Expected 434111 Cluster 2 records, got {c2_records}"
    assert c2_moving_count == 96926, f"Expected 96926 moving records, got {c2_moving_count}"
    assert c2_stopped_count == 337185, f"Expected 337185 stopped records, got {c2_stopped_count}"
    assert v31_c2_count == 239257, f"Expected 239257 VesselType 31 records, got {v31_c2_count}"
    assert v31_c2_moving_count == 56568, f"Expected 56568 moving VesselType 31 records, got {v31_c2_moving_count}"
    assert round(kpi1, 2) == 22.33, f"KPI 1 baseline mismatch: {kpi1:.2f} vs 22.33"
    assert round(kpi2, 2) == 5.70, f"KPI 2 baseline mismatch: {kpi2:.2f} vs 5.70"
    assert round(kpi3, 2) == 77.67, f"KPI 3 baseline mismatch: {kpi3:.2f} vs 77.67"
    assert round(kpi4, 2) == 18.79, f"KPI 4 baseline mismatch: {kpi4:.2f} vs 18.79"
    assert round(kpi5, 2) == 249.68, f"KPI 5 baseline mismatch: {kpi5:.2f} vs 249.68"
    assert round(kpi6, 2) == 55.11, f"KPI 6 baseline mismatch: {kpi6:.2f} vs 55.11"
    print(">> ALL BASELINE KPI ASSERTIONS PASSED WITH ZERO DISCREPANCY.")

    # Distance distribution inspection
    print("\n--- 6. DISTANCE DISTRIBUTION INSPECTION (dist_km) ---")
    dist_stats = c2['dist_km'].describe(percentiles=[0.05, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99])
    print(dist_stats)
    dist_extreme = int((c2['dist_km'] > 1000.0).sum())
    print(f"Observations with straight-line distance > 1000 km: {dist_extreme:,} ({dist_extreme / c2_records * 100:.3f}%)")

    # 7. Cluster Summary
    print("\n--- 7. EXPORTING CLUSTER SUMMARY ---")
    cluster_summary = df.groupby('dest_cluster').agg({
        'MMSI': 'nunique',
        'LAT': ['min', 'max', 'mean'],
        'LON': ['min', 'max', 'mean'],
        'dest_lat': 'first',
        'dest_lon': 'first',
        'dist_km': 'mean',
        'Speed_Category': lambda x: (x == 'Stopped').sum()
    })
    cluster_summary.columns = [
        'UNIQUE_MMSI', 'MIN_LAT', 'MAX_LAT', 'MEAN_LAT',
        'MIN_LON', 'MAX_LON', 'MEAN_LON', 'DEST_LAT', 'DEST_LON',
        'MEAN_DIST_KM', 'STOPPED_PINGS'
    ]
    cluster_summary['TOTAL_PINGS'] = df['dest_cluster'].value_counts().sort_index()
    cluster_summary['STOPPED_PCT'] = (cluster_summary['STOPPED_PINGS'] / cluster_summary['TOTAL_PINGS']) * 100
    cluster_summary_path = REPORTS_DIR / "ais_clusters_summary.csv"
    cluster_summary.to_csv(cluster_summary_path)
    print(f"Saved: {cluster_summary_path}")

    # 8. Visualizations Generation
    print("\n--- 8. GENERATING CHARTS ---")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Chart 12: Vessel Types Overall vs Cluster 2
    vt_counts_overall = df['VesselType'].value_counts()
    vt_counts_c2 = c2['VesselType'].value_counts()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    top_vt_overall = vt_counts_overall.head(7)
    axes[0].bar(top_vt_overall.index.astype(str), top_vt_overall.values / 1e3, color='#2b5c8f')
    axes[0].set_title("Top Vessel Types Nationwide (N=1.09M)", fontsize=11, fontweight='bold')
    axes[0].set_xlabel("VesselType Code")
    axes[0].set_ylabel("Records (in Thousands)")

    top_vt_c2 = vt_counts_c2.head(7)
    axes[1].bar(top_vt_c2.index.astype(str), top_vt_c2.values / 1e3, color='#e26d5c')
    axes[1].set_title(f"Top Vessel Types: Cluster {CLUSTER_ID} - Gulf of Mexico (N=434K)", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("VesselType Code")
    axes[1].set_ylabel("Records (in Thousands)")
    plt.tight_layout()
    chart12_path = FIGURES_DIR / "12_ais_vessel_types_overall_vs_cluster2.png"
    fig.savefig(chart12_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart12_path}")

    # Chart 13: Speed Category and SOG Distribution
    speed_c2 = c2['Speed_Category'].value_counts()
    speed_c2_pct = (speed_c2 / c2_records) * 100
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].bar(speed_c2_pct.index, speed_c2_pct.values, color=['#7f7f7f', '#4a90e2', '#50e3c2', '#f5a623'])
    axes[0].set_title(f"Speed Categories: Cluster {CLUSTER_ID} (Gulf of Mexico)", fontsize=11, fontweight='bold')
    axes[0].set_ylabel("Percentage of Observations (%)")
    for i, v in enumerate(speed_c2_pct.values):
        axes[0].text(i, v + 1, f"{v:.1f}%", ha='center', fontweight='bold')

    sns.histplot(c2_moving[c2_moving['SOG'] <= 25]['SOG'], bins=40, kde=True, ax=axes[1], color='#2ca02c')
    axes[1].set_title("Speed Over Ground (SOG) Distribution: Moving Vessels", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("SOG (Knots)")
    axes[1].set_ylabel("Density / Count")
    axes[1].axvline(v31_c2_moving['SOG'].mean(), color='red', linestyle='--',
                    label=f"Type 31 Mean: {v31_c2_moving['SOG'].mean():.2f} kn")
    axes[1].legend()
    plt.tight_layout()
    chart13_path = FIGURES_DIR / "13_ais_speed_category_and_sog_distribution.png"
    fig.savefig(chart13_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart13_path}")

    # Chart 14: Spatial Distribution in Gulf of Mexico (Sampling 20,000 observations)
    fig, ax = plt.subplots(figsize=(11, 7))
    sample_c2 = c2.sample(n=min(20000, len(c2)), random_state=42)
    scatter = ax.scatter(
        sample_c2['LON'], sample_c2['LAT'],
        c=sample_c2['SOG'].clip(upper=20),
        cmap='viridis',
        alpha=0.4,
        s=4
    )
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label("Speed Over Ground (SOG Knots, clipped at 20)", fontsize=10)
    ax.scatter(dest_lon_c2, dest_lat_c2, color='red', marker='X', s=180, edgecolors='black',
               label=f"Cluster {CLUSTER_ID} Center ({dest_lat_c2:.2f}, {dest_lon_c2:.2f})")
    ax.set_title(f"Spatial Vessel Activity in Gulf of Mexico (Cluster {CLUSTER_ID} Sample)", fontsize=13, fontweight='bold')
    ax.set_xlabel("Longitude (Degrees West)", fontsize=11)
    ax.set_ylabel("Latitude (Degrees North)", fontsize=11)
    ax.set_xlim(-98, -87)
    ax.set_ylim(25, 31)
    ax.legend(loc='lower left', fontsize=10)
    plt.tight_layout()
    chart14_path = FIGURES_DIR / "14_ais_spatial_scatter_density_cluster2.png"
    fig.savefig(chart14_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart14_path}")

    # Chart 15: 6 Official KPIs Dashboard Visual with Neutral Wording
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    kpi_items = [
        ("Fleet Movement Activity Rate", f"{kpis['KPI_1_Fleet_Movement_Activity_Rate_Pct']}%", "Moving / Total Cluster 2", "#1f77b4"),
        ("Avg Operating Speed (Type 31)", f"{kpis['KPI_2_Average_Vessel_Operating_Speed_Knots']} kn", "Type 31 Moving SOG", "#2ca02c"),
        ("Fleet Stopped Activity Ratio", f"{kpis['KPI_3_Fleet_Stopped_Activity_Ratio_Pct']}%", "Stopped / Total Cluster 2", "#d62728"),
        ("Estimated Transit Duration", f"{kpis['KPI_4_Estimated_Transit_Duration_Hours']} hrs", "Median ETA (Moving Observations)", "#9467bd"),
        ("Avg Destination Distance", f"{kpis['KPI_5_Average_Destination_Distance_KM']} km", "Straight-Line to Cluster Center", "#ff7f0e"),
        ("Offshore Logistics Concentration", f"{kpis['KPI_6_Offshore_Logistics_Fleet_Concentration_Pct']}%", "Type 31 Share in Cluster 2", "#8c564b")
    ]
    for idx, (title, val_str, desc, col) in enumerate(kpi_items):
        r, c = idx // 3, idx % 3
        ax = axes[r, c]
        ax.set_facecolor('#f8f9fa')
        ax.text(0.5, 0.65, val_str, ha='center', va='center', fontsize=26, fontweight='bold', color=col)
        ax.text(0.5, 0.35, title, ha='center', va='center', fontsize=11, fontweight='bold', color='#333333')
        ax.text(0.5, 0.18, desc, ha='center', va='center', fontsize=9, color='#666666', style='italic')
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(col)
            spine.set_linewidth(2)
    plt.suptitle("Offshore Logistics Performance Analysis: 6 Key Performance Indicators (Cluster 2 - Gulf of Mexico)",
                 fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    chart15_path = FIGURES_DIR / "15_ais_kpi_dashboard_metrics.png"
    fig.savefig(chart15_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart15_path}")

    # 9. Save JSON Metrics and Statistics
    metrics = {
        "dataset_name": "processed_AIS_dataset.csv",
        "total_records": total_records,
        "unique_mmsi": int(df['MMSI'].nunique()),
        "unique_vessels_named": int(df['VesselName'].dropna().nunique()),
        "exact_duplicates": exact_dups,
        "grain_duplicates_mmsi_datetime": grain_dups,
        "cluster_2_focus": {
            "total_pings": c2_records,
            "pct_of_all_ais": round(float(c2_records / total_records * 100), 2),
            "unique_vessels": c2_mmsi,
            "vessel_type_31_pings": v31_c2_count,
            "vessel_type_31_moving_pings": v31_c2_moving_count,
            "vessel_type_31_pct": round(float(v31_c2_count / c2_records * 100), 2),
            "destination_coordinates": [dest_lat_c2, dest_lon_c2]
        },
        "six_kpi_metrics": kpis,
        "data_limitations_boundary": [
            "AIS records vessel movement telemetrically (LAT, LON, SOG, COG, Heading, Status, Speed_Category).",
            "AIS does NOT record cargo manifests, commercial freight delivery contracts, or fuel consumption.",
            "AIS does NOT contain proof of cargo transfer or verified terminal on-time delivery timestamps.",
            "VesselType 31.0 represents transponder numeric code; it is not assumed to be exclusively PSV/OSV.",
            "dist_km represents straight-line geographic distance to mathematical cluster center, not voyage distance.",
            "ETA_hours is an instrument-derived estimate capped at 72 hours, not guaranteed transit duration."
        ]
    }

    metrics_path = REPORTS_DIR / "eda_ais_metrics.json"
    with open(metrics_path, "w", encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    stats_path = REPORTS_DIR / "ais_cluster2_moving_statistics.csv"
    c2_moving.describe().T.to_csv(stats_path)
    print(f"\nSaved metrics: {metrics_path}")
    print(f"Saved moving stats: {stats_path}")
    print("=" * 75)
    print("EDA AIS EXECUTION COMPLETED SUCCESSFULLY WITH ALL CHECKS PASSED.")
    print("=" * 75)


if __name__ == "__main__":
    main()
