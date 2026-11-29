"""
EDA and Pre-ETL script for AIS ETA Distribution Analysis (processed_AIS_dataset.csv).
Part of Offshore Supply Logistics Performance Analysis in Gulf of Mexico.
PT Batam Aero Technic DWBI Project.

Refactored & Hardened Version:
- Strict path resolution via pathlib.Path
- Full data quality auditing on ETA (negative, missing, capped values)
- Explicit reconciliation with KPI 4 (Estimated Transit Duration)
- Clear separation between All Cluster 2 observations and Moving observations
- Neutral terminology and transparent visualization
"""

import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/matplotlib')
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ------------------------------------------------------------------
# Constants and Configuration
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_PATHS = [
    ROOT / "data" / "raw" / "ais" / "processed_AIS_dataset.csv",
    ROOT / "processed_AIS_dataset.csv",
]
CLUSTER_ID = 2
ETA_CAP = 72.0
MOVING_CATEGORIES = ['Slow', 'Moderate', 'Fast']
STOPPED_CATEGORIES = ['Stopped']

REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
FIG_PATH = FIGURES_DIR / "16_ais_eta_hours_distribution.png"
JSON_PATH = REPORTS_DIR / "eda_eta_metrics.json"


def find_dataset() -> Path:
    """Locate the dataset from canonical path or fallback."""
    for p in CANDIDATE_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError(
        "processed_AIS_dataset.csv tidak ditemukan di:\n  "
        + "\n  ".join(str(p) for p in CANDIDATE_PATHS)
    )


def find_column(columns, *keywords):
    """Search column name case-insensitively."""
    lower = {c.lower(): c for c in columns}
    for kw in keywords:
        if kw.lower() in lower:
            return lower[kw.lower()]
    for kw in keywords:
        for lc, orig in lower.items():
            if kw.lower() in lc:
                return orig
    return None


def summarize_eta_series(d: pd.DataFrame, eta_col: str, label: str) -> dict:
    """Compute comprehensive ETA statistics including ceiling effect metrics."""
    eta = pd.to_numeric(d[eta_col], errors="coerce").dropna()
    total_recs = int(len(d))
    valid_recs = int(len(eta))
    missing_recs = total_recs - valid_recs

    neg_recs = int((eta < 0).sum())
    capped_mask = np.isclose(eta, ETA_CAP)
    capped_recs = int(capped_mask.sum())
    capped_pct = round(float(capped_recs / valid_recs * 100), 2) if valid_recs > 0 else 0.0

    uncapped = eta[~capped_mask]
    median_all = round(float(eta.median()), 4) if valid_recs > 0 else None
    median_uncapped = round(float(uncapped.median()), 4) if len(uncapped) > 0 else None
    mean_all = round(float(eta.mean()), 4) if valid_recs > 0 else None
    min_val = round(float(eta.min()), 4) if valid_recs > 0 else None
    max_val = round(float(eta.max()), 4) if valid_recs > 0 else None

    return {
        "scope": label,
        "total_records": total_recs,
        "eta_valid_records": valid_recs,
        "eta_missing_records": missing_recs,
        "eta_negative_records": neg_recs,
        "eta_min": min_val,
        "eta_max": max_val,
        "capped_72h_records": capped_recs,
        "capped_72h_pct": capped_pct,
        "mean_all": mean_all,
        "median_all": median_all,
        "median_excluding_cap": median_uncapped
    }


def main():
    print("=" * 75)
    print("STARTING AUDITED ETL/EDA: AIS ETA Distribution Analysis")
    print("=" * 75)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    data_path = find_dataset()
    print(f"Loading data from: {data_path}")

    # Inspect columns in header
    header = pd.read_csv(data_path, nrows=0).columns
    eta_col = find_column(header, "ETA_hours", "eta")
    sog_col = find_column(header, "SOG")
    clu_col = find_column(header, "dest_cluster", "cluster")
    spd_col = find_column(header, "Speed_Category", "speed")

    if not eta_col or not clu_col or not spd_col:
        raise KeyError(
            f"Required columns missing. Found: ETA='{eta_col}', Cluster='{clu_col}', Speed_Category='{spd_col}'"
        )

    usecols = [c for c in (eta_col, sog_col, clu_col, spd_col) if c]
    print(f"Loaded columns: {usecols}")

    df = pd.read_csv(data_path, usecols=usecols)
    total_records = len(df)
    print(f"Total Rows Loaded: {total_records:,}")

    # Ensure numeric types
    df[eta_col] = pd.to_numeric(df[eta_col], errors="coerce")
    df[clu_col] = pd.to_numeric(df[clu_col], errors="coerce")
    if sog_col:
        df[sog_col] = pd.to_numeric(df[sog_col], errors="coerce")

    # 1. Overall Dataset Summary
    print("\n--- 1. OVERALL NATIONWIDE ETA DISTRIBUTION ---")
    overall = summarize_eta_series(df, eta_col, "overall_nationwide")
    for k, v in overall.items():
        print(f"  {k:28s}: {v}")

    # 2. Cluster 2 Overall Summary
    print(f"\n--- 2. CLUSTER {CLUSTER_ID} (GULF OF MEXICO) ALL OBSERVATIONS ---")
    c2 = df[df[clu_col] == CLUSTER_ID].copy()
    c2_all = summarize_eta_series(c2, eta_col, f"cluster_{CLUSTER_ID}_all")
    for k, v in c2_all.items():
        print(f"  {k:28s}: {v}")

    # 3. Cluster 2 Moving vs Stopped Breakdown
    print(f"\n--- 3. CLUSTER {CLUSTER_ID} MOVING OBSERVATIONS (KPI 4 BASIS) ---")
    c2_moving = c2[c2[spd_col].isin(MOVING_CATEGORIES)].copy()
    c2_stopped = c2[c2[spd_col].isin(STOPPED_CATEGORIES)].copy()

    c2_moving_summary = summarize_eta_series(c2_moving, eta_col, f"cluster_{CLUSTER_ID}_moving")
    c2_stopped_summary = summarize_eta_series(c2_stopped, eta_col, f"cluster_{CLUSTER_ID}_stopped")

    print("\nCluster 2 Moving Observations ETA Summary:")
    for k, v in c2_moving_summary.items():
        print(f"  {k:28s}: {v}")

    print("\nCluster 2 Stopped Observations ETA Summary:")
    for k, v in c2_stopped_summary.items():
        print(f"  {k:28s}: {v}")

    # 4. Strict Baseline Assertions & Reconciliation with KPI 4
    print("\n--- 4. STRICT BASELINE VALIDATION ---")
    assert overall["total_records"] == 1098966
    assert c2_all["total_records"] == 434111
    assert c2_moving_summary["total_records"] == 96926
    assert c2_stopped_summary["total_records"] == 337185
    assert overall["capped_72h_records"] == 796842
    assert c2_all["capped_72h_records"] == 327210
    assert c2_moving_summary["capped_72h_records"] == 1563
    assert round(c2_moving_summary["capped_72h_pct"], 2) == 1.61
    assert round(c2_moving_summary["median_all"], 2) == 18.79
    assert round(c2_moving_summary["median_excluding_cap"], 2) == 18.52
    print(">> ALL ETA STATISTICAL ASSERTIONS PASSED WITH ZERO DISCREPANCY.")
    print(f">> KPI 4 RECONCILIATION CONFIRMED: Moving Median = {c2_moving_summary['median_all']:.2f} hours (18.79 h)")

    # 5. Export JSON Metrics
    metrics_payload = {
        "overall": overall,
        "cluster_2": c2_all,
        "cluster_2_moving_kpi4": c2_moving_summary,
        "cluster_2_stopped": c2_stopped_summary,
        "methodological_notes": [
            "ETA_hours represents kinematic estimated time of arrival derived from vessel transponder telemetry.",
            "A ceiling effect of 72.0 hours is present in 72.51% of nationwide records and 75.37% of Cluster 2 records.",
            "For Stopped vessels (SOG <= 2.0 kn), 96.58% are capped at 72.0 hours due to stationary status.",
            "For Moving vessels (KPI 4 population), only 1.61% (1,563 observations) are capped at 72.0 hours.",
            "KPI 4 is formally defined as the median ETA of Moving observations in Cluster 2 (18.79 hours)."
        ]
    }
    JSON_PATH.write_text(json.dumps(metrics_payload, indent=2))
    print(f"\nSaved metrics: {JSON_PATH}")

    # 6. Visualizations (Cluster 2 All vs Moving)
    print("\n--- 5. GENERATING VISUALIZATION ---")
    eta_all = c2[eta_col].dropna()
    capped_all = np.isclose(eta_all, ETA_CAP)

    eta_mov = c2_moving[eta_col].dropna()
    capped_mov = np.isclose(eta_mov, ETA_CAP)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Panel A: All Cluster 2 Observations
    bins = np.arange(0, ETA_CAP + 4, 2)
    axes[0].hist(eta_all[~capped_all], bins=bins, color="#4C72B0", label="ETA < 72 jam", alpha=0.9)
    axes[0].hist(eta_all[capped_all], bins=bins, color="#DD8452", label="ETA = 72 jam (Batas Atas)", alpha=0.9)
    axes[0].set_title("(a) Seluruh Observasi Kluster 2 (N=434.111)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("ETA_hours (jam)", fontsize=10)
    axes[0].set_ylabel("Jumlah Observasi", fontsize=10)
    axes[0].legend(frameon=True, loc="upper center")
    axes[0].annotate(
        f"{c2_all['capped_72h_pct']}% record\nbernilai tepat 72 jam",
        xy=(ETA_CAP - 2, axes[0].get_ylim()[1] * 0.8),
        ha="right", va="top", fontsize=9, fontweight="bold"
    )

    # Panel B: Moving Observations (KPI 4 Basis)
    axes[1].hist(eta_mov[~capped_mov], bins=bins, color="#2ca02c", label="Moving ETA < 72 jam", alpha=0.85)
    axes[1].hist(eta_mov[capped_mov], bins=bins, color="#DD8452", label="Moving ETA = 72 jam (1.61%)", alpha=0.85)
    med_mov = c2_moving_summary["median_all"]
    axes[1].axvline(med_mov, color="black", linestyle="--", linewidth=1.5, label=f"Median KPI 4 = {med_mov:.2f} jam")
    axes[1].set_title("(b) Observasi Bergerak / Moving Kluster 2 (N=96.926, KPI 4 Basis)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("ETA_hours (jam)", fontsize=10)
    axes[1].set_ylabel("Jumlah Observasi", fontsize=10)
    axes[1].legend(frameon=True, loc="upper right")

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(FIG_PATH, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved figure : {FIG_PATH}")

    print("=" * 75)
    print("EDA AIS ETA DISTRIBUTION ANALYSIS COMPLETED SUCCESSFULLY.")
    print("=" * 75)


if __name__ == "__main__":
    main()
