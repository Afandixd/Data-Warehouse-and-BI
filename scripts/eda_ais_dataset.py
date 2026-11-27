"""
EDA script for Processed AIS Dataset (processed_AIS_dataset.csv).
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
    print("STARTING EDA: Processed AIS Dataset (processed_AIS_dataset.csv)")
    print("=" * 70)

    orig_path = "processed_AIS_dataset.csv"
    raw_path = "data/raw/ais/processed_AIS_dataset.csv"
    reports_fig_dir = "reports/figures"
    reports_dir = "reports"
    os.makedirs(reports_fig_dir, exist_ok=True)

    # 1. Integrity check
    print("\n--- 1. INTEGRITY VALIDATION ---")
    orig_hash = compute_file_hash(orig_path)
    raw_hash = compute_file_hash(raw_path)
    orig_size = os.path.getsize(orig_path)
    raw_size = os.path.getsize(raw_path)

    print(f"Original file: {orig_path} (Size: {orig_size:,} bytes, MD5: {orig_hash})")
    print(f"Raw copy file: {raw_path} (Size: {raw_size:,} bytes, MD5: {raw_hash})")
    assert orig_hash == raw_hash, "MD5 mismatch between original and raw AIS dataset!"
    print(">> INTEGRITY CHECK PASSED: Byte-level and hash match 100%.")

    # 2. Loading dataset
    print("\n--- 2. LOADING DATASET WITH PANDAS ---")
    df = pd.read_csv(raw_path)
    total_records = len(df)
    print(f"Total Rows: {total_records:,}")
    print(f"Total Columns: {len(df.columns)}")
    print(f"Column Names: {list(df.columns)}")
    print(f"Memory Usage: {df.memory_usage(deep=True).sum() / (1024*1024):.2f} MB")

    # 3. Data Quality: Missing Values, Duplicates, and Validity
    print("\n--- 3. DATA QUALITY: MISSING VALUES & DUPLICATES ---")
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / total_records) * 100
    missing_df = pd.DataFrame({'Missing_Count': missing_counts, 'Missing_Pct': missing_pct})
    print("Columns with missing values:")
    print(missing_df[missing_df['Missing_Count'] > 0])

    exact_dups = df.duplicated().sum()
    mmsi_dt_dups = df.duplicated(subset=['MMSI', 'BaseDateTime']).sum()
    print(f"\nExact duplicate rows: {exact_dups}")
    print(f"Duplicates on (MMSI, BaseDateTime): {mmsi_dt_dups}")

    # Coordinate validity
    valid_lat = df['LAT'].between(-90, 90).all()
    valid_lon = df['LON'].between(-180, 180).all()
    print(f"Valid LAT [-90, 90]: {valid_lat} (min={df['LAT'].min():.4f}, max={df['LAT'].max():.4f})")
    print(f"Valid LON [-180, 180]: {valid_lon} (min={df['LON'].min():.4f}, max={df['LON'].max():.4f})")

    # SOG and ETA validity
    print(f"SOG range: {df['SOG'].min()} to {df['SOG'].max()} knots (values > 40 kn: {(df['SOG'] > 40).sum():,})")
    print(f"dist_km range: {df['dist_km'].min():.2f} to {df['dist_km'].max():.2f} km")
    print(f"ETA_hours range: {df['ETA_hours'].min():.2f} to {df['ETA_hours'].max():.2f} hours (Capped at 72h: {(df['ETA_hours'] == 72).sum():,} rows / {(df['ETA_hours'] == 72).sum()/total_records*100:.1f}%)")

    # 4. Vessel Type Analysis
    print("\n--- 4. VESSEL TYPE ANALYSIS ---")
    vt_counts = df['VesselType'].value_counts()
    print("Top 10 Vessel Types Overall:")
    print(vt_counts.head(10))

    # 5. Geographic Clusters & Cluster 2 (Gulf of Mexico) Deep Dive
    print("\n--- 5. GEOGRAPHIC CLUSTERS & GULF OF MEXICO FOCUS (CLUSTER 2) ---")
    cluster_summary = df.groupby('dest_cluster').agg({
        'MMSI': 'nunique',
        'LAT': ['min', 'max', 'mean'],
        'LON': ['min', 'max', 'mean'],
        'dest_lat': 'first',
        'dest_lon': 'first',
        'dist_km': 'mean',
        'Speed_Category': lambda x: (x == 'Stopped').sum()
    })
    cluster_summary.columns = ['UNIQUE_MMSI', 'MIN_LAT', 'MAX_LAT', 'MEAN_LAT', 'MIN_LON', 'MAX_LON', 'MEAN_LON', 'DEST_LAT', 'DEST_LON', 'MEAN_DIST_KM', 'STOPPED_PINGS']
    cluster_summary['TOTAL_PINGS'] = df['dest_cluster'].value_counts().sort_index()
    cluster_summary['STOPPED_PCT'] = (cluster_summary['STOPPED_PINGS'] / cluster_summary['TOTAL_PINGS']) * 100
    cluster_summary.to_csv(os.path.join(reports_dir, "ais_clusters_summary.csv"))
    print("Cluster Summary saved to reports/ais_clusters_summary.csv")

    c2 = df[df['dest_cluster'] == 2].copy()
    c2_records = len(c2)
    c2_mmsi = c2['MMSI'].nunique()
    print(f"\nCluster 2 (Gulf of Mexico) Total Records: {c2_records:,} ({c2_records/total_records*100:.2f}%)")
    print(f"Cluster 2 Unique Vessels: {c2_mmsi:,}")
    print(f"Cluster 2 Center: Lat {c2['dest_lat'].iloc[0]:.4f}, Lon {c2['dest_lon'].iloc[0]:.4f}")

    # Vessel types in Cluster 2
    vt_c2 = c2['VesselType'].value_counts()
    print("\nTop 5 Vessel Types in Cluster 2:")
    print(vt_c2.head(5))
    v31_c2_count = vt_c2.get(31.0, 0)
    print(f">> VesselType 31 (Towing/Offshore Supply) in Cluster 2: {v31_c2_count:,} ({v31_c2_count/c2_records*100:.2f}%)")

    # 6. Movement Dynamics, Speed & ETA in Cluster 2
    print("\n--- 6. OPERATIONAL DYNAMICS IN CLUSTER 2 ---")
    speed_c2 = c2['Speed_Category'].value_counts()
    print("Speed Category Distribution in Cluster 2:")
    print(speed_c2)

    # Define moving using Speed_Category for consistency with KPI 3
    # Speed_Category is mutually exclusive: Stopped, Slow, Moderate, Fast
    c2_moving = c2[c2['Speed_Category'] != 'Stopped']
    c2_moving_count = len(c2_moving)
    c2_stopped_count = (c2['Speed_Category'] == 'Stopped').sum()
    print(f"\nMoving Vessels in Cluster 2 (Non-Stopped): {c2_moving_count:,} ({c2_moving_count/c2_records*100:.2f}%)")
    print(f"Stopped Vessels in Cluster 2: {c2_stopped_count:,} ({c2_stopped_count/c2_records*100:.2f}%)")
    print(f"Moving + Stopped = {c2_moving_count + c2_stopped_count:,} ({(c2_moving_count + c2_stopped_count)/c2_records*100:.2f}%) [Must be 100%]")
    print(f"Moving SOG stats (knots):\n{c2_moving['SOG'].describe()}")
    print(f"Moving ETA stats (hours):\n{c2_moving['ETA_hours'].describe()}")
    print(f"Distance stats (km):\n{c2['dist_km'].describe()}")

    # VesselType 31 moving dynamics (using Speed_Category != 'Stopped')
    v31_c2_moving = c2[(c2['VesselType'] == 31.0) & (c2['Speed_Category'] != 'Stopped')]
    print(f"\nMoving Type 31 Vessels in Cluster 2: {len(v31_c2_moving):,}")
    print(f"Moving Type 31 SOG mean: {v31_c2_moving['SOG'].mean():.2f} kn, median: {v31_c2_moving['SOG'].median():.2f} kn")
    print(f"Moving Type 31 ETA_hours mean: {v31_c2_moving['ETA_hours'].mean():.2f} h, median: {v31_c2_moving['ETA_hours'].median():.2f} h")

    # 7. Six Offshore Logistics KPIs Calculation
    print("\n--- 7. EVALUATION OF 6 OFFSHORE LOGISTICS KPIS ---")
    kpis = {
        "KPI_1_Moving_Activity_Rate_Pct": round(float((c2_moving_count / c2_records) * 100), 2),
        "KPI_2_Average_Operational_Transit_Speed_Knots": round(float(v31_c2_moving['SOG'].mean()), 2),
        "KPI_3_Stopped_Ping_Ratio_Pct": round(float(c2_stopped_count / c2_records * 100), 2),
        "KPI_4_Median_Estimated_Transit_Duration_Hours": round(float(c2_moving['ETA_hours'].median()), 2),
        "KPI_5_Average_Hub_Distance_KM": round(float(c2['dist_km'].mean()), 2),
        "KPI_6_Offshore_Fleet_Intensity_Pct": round(float((v31_c2_count / c2_records) * 100), 2)
    }
    # Validate KPI 1 + KPI 3 = 100%
    kpi_sum = kpis["KPI_1_Moving_Activity_Rate_Pct"] + kpis["KPI_3_Stopped_Ping_Ratio_Pct"]
    print(f"  VALIDATION: KPI_1 + KPI_3 = {kpi_sum}% (must be 100%)")
    for k, v in kpis.items():
        print(f"  {k}: {v}")

    # 8. Visualizations Generation
    print("\n--- 8. GENERATING VISUALIZATIONS ---")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Chart 12: Vessel Types Overall vs Cluster 2
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    top_vt_overall = vt_counts.head(7)
    axes[0].bar(top_vt_overall.index.astype(str), top_vt_overall.values / 1e3, color='#2b5c8f')
    axes[0].set_title("Top Vessel Types Nationwide (N=1.09M)", fontsize=11, fontweight='bold')
    axes[0].set_xlabel("VesselType Code")
    axes[0].set_ylabel("Records (in Thousands)")

    top_vt_c2 = vt_c2.head(7)
    axes[1].bar(top_vt_c2.index.astype(str), top_vt_c2.values / 1e3, color='#e26d5c')
    axes[1].set_title("Top Vessel Types: Cluster 2 - Gulf of Mexico (N=434K)", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("VesselType Code")
    axes[1].set_ylabel("Records (in Thousands)")
    plt.tight_layout()
    chart12_path = os.path.join(reports_fig_dir, "12_ais_vessel_types_overall_vs_cluster2.png")
    fig.savefig(chart12_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart12_path}")

    # Chart 13: Speed Category and SOG Distribution
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    speed_c2_pct = (speed_c2 / c2_records) * 100
    axes[0].bar(speed_c2_pct.index, speed_c2_pct.values, color=['#7f7f7f', '#4a90e2', '#50e3c2', '#f5a623'])
    axes[0].set_title("Speed Categories: Cluster 2 (Gulf of Mexico)", fontsize=11, fontweight='bold')
    axes[0].set_ylabel("Percentage of Pings (%)")
    for i, v in enumerate(speed_c2_pct.values):
        axes[0].text(i, v + 1, f"{v:.1f}%", ha='center', fontweight='bold')

    # SOG histogram for moving vessels (clipped at 25 kn for readability)
    sns.histplot(c2_moving[c2_moving['SOG'] <= 25]['SOG'], bins=40, kde=True, ax=axes[1], color='#2ca02c')
    axes[1].set_title("Speed Over Ground (SOG) Distribution: Moving Vessels", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("SOG (Knots)")
    axes[1].set_ylabel("Density / Count")
    axes[1].axvline(v31_c2_moving['SOG'].mean(), color='red', linestyle='--', label=f"Type 31 Mean: {v31_c2_moving['SOG'].mean():.1f} kn")
    axes[1].legend()
    plt.tight_layout()
    chart13_path = os.path.join(reports_fig_dir, "13_ais_speed_category_and_sog_distribution.png")
    fig.savefig(chart13_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart13_path}")

    # Chart 14: Spatial Distribution in Gulf of Mexico (Sampling 20,000 pings for clean rendering)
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
    cbar.set_label("Speed Over Ground (SOG Knots, capped at 20)", fontsize=10)

    # Plot destination cluster center
    ax.scatter(c2['dest_lon'].iloc[0], c2['dest_lat'].iloc[0], color='red', marker='X', s=180, edgecolors='black', label=f"Cluster 2 Destination ({c2['dest_lat'].iloc[0]:.2f}, {c2['dest_lon'].iloc[0]:.2f})")
    ax.set_title("Spatial Vessel Activity in Gulf of Mexico (Cluster 2 Sample)", fontsize=13, fontweight='bold')
    ax.set_xlabel("Longitude (Degrees West)", fontsize=11)
    ax.set_ylabel("Latitude (Degrees North)", fontsize=11)
    ax.set_xlim(-98, -87)
    ax.set_ylim(25, 31)
    ax.legend(loc='lower left', fontsize=10)
    plt.tight_layout()
    chart14_path = os.path.join(reports_fig_dir, "14_ais_spatial_scatter_density_cluster2.png")
    fig.savefig(chart14_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart14_path}")

    # Chart 15: 6 KPIs Dashboard Visual
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    kpi_items = [
        ("Moving Activity Rate", f"{kpis['KPI_1_Moving_Activity_Rate_Pct']}%", "Non-Stopped / Total Pings", "#1f77b4"),
        ("Avg Transit Speed (OSV)", f"{kpis['KPI_2_Average_Operational_Transit_Speed_Knots']} kn", "Type 31 Moving SOG", "#2ca02c"),
        ("Stopped Ping Ratio", f"{kpis['KPI_3_Stopped_Ping_Ratio_Pct']}%", "Stopped / Total Pings", "#d62728"),
        ("Median Est. Transit", f"{kpis['KPI_4_Median_Estimated_Transit_Duration_Hours']} hrs", "ETA for Moving Ships", "#9467bd"),
        ("Avg Hub Distance", f"{kpis['KPI_5_Average_Hub_Distance_KM']} km", "Distance to Cluster Center", "#ff7f0e"),
        ("Offshore Fleet Intensity", f"{kpis['KPI_6_Offshore_Fleet_Intensity_Pct']}%", "Type 31 Share in Cluster 2", "#8c564b")
    ]
    for idx, (title, val_str, desc, col) in enumerate(kpi_items):
        r, c = idx // 3, idx % 3
        ax = axes[r, c]
        ax.set_facecolor('#f8f9fa')
        ax.text(0.5, 0.65, val_str, ha='center', va='center', fontsize=26, fontweight='bold', color=col)
        ax.text(0.5, 0.35, title, ha='center', va='center', fontsize=12, fontweight='bold', color='#333333')
        ax.text(0.5, 0.18, desc, ha='center', va='center', fontsize=9, color='#666666', style='italic')
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(col)
            spine.set_linewidth(2)
    plt.suptitle("Offshore Logistics Performance Analysis: 6 Key Performance Indicators (Cluster 2 - Gulf of Mexico)", fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    chart15_path = os.path.join(reports_fig_dir, "15_ais_kpi_dashboard_metrics.png")
    fig.savefig(chart15_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {chart15_path}")

    # 9. Save JSON metrics and summary CSV
    metrics = {
        "dataset_name": "processed_AIS_dataset.csv",
        "total_records": total_records,
        "unique_mmsi": int(df['MMSI'].nunique()),
        "unique_vessels_named": int(df['VesselName'].dropna().nunique()),
        "exact_duplicates": int(exact_dups),
        "cluster_2_focus": {
            "total_pings": c2_records,
            "pct_of_all_ais": round(float(c2_records / total_records * 100), 2),
            "unique_vessels": c2_mmsi,
            "vessel_type_31_pings": int(v31_c2_count),
            "vessel_type_31_pct": round(float(v31_c2_count / c2_records * 100), 2),
            "destination_coordinates": [float(c2['dest_lat'].iloc[0]), float(c2['dest_lon'].iloc[0])]
        },
        "six_kpi_metrics": kpis,
        "data_limitations_boundary": [
            "AIS records vessel movement only (telemetry: LAT, LON, SOG, COG, Heading, Status).",
            "AIS does NOT directly record cargo types, cargo manifest quantities, or freight contracts.",
            "AIS does NOT contain operator delivery schedules, on-time delivery timestamps, or proof of transfer.",
            "Spatial proximity to lease coordinates indicates maritime presence, NOT verified cargo drop-off."
        ]
    }

    with open(os.path.join(reports_dir, "eda_ais_metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    c2_moving.describe().T.to_csv(os.path.join(reports_dir, "ais_cluster2_moving_statistics.csv"))
    print("\nMetrics and summary tables saved successfully to reports/")
    print("=" * 70)
    print("EDA AIS EXECUTION FINISHED SUCCESSFULLY.")
    print("=" * 70)

if __name__ == "__main__":
    main()
