import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # simpan ke file, tanpa jendela pop-up
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ------------------------------------------------------------------
# Konfigurasi
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]          # folder tubes/
CANDIDATE_PATHS = [
    ROOT / "processed_AIS_dataset.csv",
    ROOT / "data" / "raw" / "ais" / "processed_AIS_dataset.csv",
]
CLUSTER_ID = 2
ETA_CAP = 72.0
FIG_PATH = ROOT / "reports" / "figures" / "16_ais_eta_hours_distribution.png"
JSON_PATH = ROOT / "reports" / "eda_eta_metrics.json"


def find_dataset() -> Path:
    for p in CANDIDATE_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError(
        "processed_AIS_dataset.csv tidak ditemukan di:\n  "
        + "\n  ".join(str(p) for p in CANDIDATE_PATHS)
    )


def find_column(columns, *keywords):
    """Cari nama kolom secara case-insensitive (mis. 'ETA_hours', 'eta_hours')."""
    lower = {c.lower(): c for c in columns}
    for kw in keywords:                       # cocok persis dulu
        if kw.lower() in lower:
            return lower[kw.lower()]
    for kw in keywords:                       # lalu cocok sebagian
        for lc, orig in lower.items():
            if kw.lower() in lc:
                return orig
    return None


def main():
    path = find_dataset()
    header = pd.read_csv(path, nrows=0).columns

    eta_col = find_column(header, "ETA_hours", "eta")
    sog_col = find_column(header, "SOG")
    clu_col = find_column(header, "cluster")
    if eta_col is None or clu_col is None:
        raise KeyError(f"Kolom ETA / cluster tidak ditemukan. Kolom tersedia: {list(header)}")

    usecols = [c for c in (eta_col, sog_col, clu_col) if c]
    print(f"Dataset : {path}")
    print(f"Kolom   : ETA='{eta_col}', SOG='{sog_col}', cluster='{clu_col}'")

    df = pd.read_csv(path, usecols=usecols)
    df[eta_col] = pd.to_numeric(df[eta_col], errors="coerce")
    df[clu_col] = pd.to_numeric(df[clu_col], errors="coerce")

    # ------------------------------------------------------------------
    # Statistik
    # ------------------------------------------------------------------
    def summarize(d, label):
        eta = d[eta_col].dropna()
        capped = np.isclose(eta, ETA_CAP)
        uncapped = eta[~capped]
        s = {
            "scope": label,
            "total_records": int(len(d)),
            "eta_non_null": int(len(eta)),
            "eta_max": float(eta.max()) if len(eta) else None,
            "capped_72h_records": int(capped.sum()),
            "capped_72h_pct": round(float(capped.mean() * 100), 2) if len(eta) else None,
            "median_all": round(float(eta.median()), 2) if len(eta) else None,
            "median_excluding_cap": round(float(uncapped.median()), 2) if len(uncapped) else None,
        }
        if sog_col:
            sog = pd.to_numeric(d.loc[eta.index, sog_col], errors="coerce")
            # SOG = 0 dipakai hanya sebagai gambaran, BUKAN definisi stopped final.
            zero = sog == 0
            s["capped_pct_when_sog_eq_0"] = (
                round(float(capped[zero.values].mean() * 100), 2) if zero.any() else None
            )
            s["capped_pct_when_sog_gt_0"] = (
                round(float(capped[(~zero).values].mean() * 100), 2) if (~zero).any() else None
            )
        return s

    overall = summarize(df, "overall")
    c2 = df[df[clu_col] == CLUSTER_ID]
    cluster2 = summarize(c2, f"cluster_{CLUSTER_ID}")

    for s in (overall, cluster2):
        print(f"\n=== {s['scope']} ===")
        for k, v in s.items():
            if k != "scope":
                print(f"  {k:28s}: {v}")

    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps({"overall": overall, "cluster_2": cluster2}, indent=2))
    print(f"\nMetrics disimpan: {JSON_PATH}")

    # ------------------------------------------------------------------
    # Visualisasi (Cluster 2)
    # ------------------------------------------------------------------
    eta = c2[eta_col].dropna()
    capped = np.isclose(eta, ETA_CAP)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    # Panel A: seluruh nilai -> lonjakan di 72 jam terlihat
    bins = np.arange(0, ETA_CAP + 2, 2)
    axes[0].hist(eta[~capped], bins=bins, color="#4C72B0", label="ETA < 72 jam")
    axes[0].hist(eta[capped], bins=bins, color="#DD8452", label="ETA = 72 jam (batas atas)")
    axes[0].set_title("(a) Seluruh nilai ETA_hours")
    axes[0].set_xlabel("ETA_hours (jam)")
    axes[0].set_ylabel("Jumlah record")
    axes[0].legend(frameon=False)
    axes[0].annotate(
        f"{capped.mean()*100:.1f}% record\nbernilai 72 jam",
        xy=(ETA_CAP - 1, axes[0].get_ylim()[1] * 0.9),
        ha="right", va="top", fontsize=9,
    )

    # Panel B: tanpa nilai 72 jam -> distribusi yang masih bisa dianalisis
    uncapped = eta[~capped]
    axes[1].hist(uncapped, bins=bins, color="#4C72B0")
    med = uncapped.median()
    axes[1].axvline(med, color="black", linestyle="--", linewidth=1)
    axes[1].text(med + 1, axes[1].get_ylim()[1] * 0.9, f"Median = {med:.2f} jam", fontsize=9)
    axes[1].set_title("(b) Tanpa nilai batas atas 72 jam")
    axes[1].set_xlabel("ETA_hours (jam)")
    axes[1].set_ylabel("Jumlah record")

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    FIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_PATH, dpi=300, bbox_inches="tight")
    print(f"Gambar disimpan : {FIG_PATH}")


if __name__ == "__main__":
    main()
