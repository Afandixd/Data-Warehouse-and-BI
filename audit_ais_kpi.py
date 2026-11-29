import pandas as pd
import numpy as np

FILE = "data/raw/ais/processed_AIS_dataset.csv"

print("=" * 65)
print("AIS KPI VALIDATION - CLUSTER 2")
print("=" * 65)

df = pd.read_csv(FILE)

print("\n===== 1. DATASET INFORMATION =====")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

required = [
    "dest_cluster", "Speed_Category", "VesselType",
    "SOG", "ETA_hours", "dist_km", "dest_lat", "dest_lon"
]

missing_columns = [col for col in required if col not in df.columns]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

print("\n===== 2. CLUSTER 2 FILTER =====")
c2 = df[df["dest_cluster"] == 2].copy()

total = len(c2)
print("Total Cluster 2 observations:", total)

if total == 0:
    raise ValueError("Cluster 2 contains no observations.")

print("\n===== 3. SPEED CATEGORY DISTRIBUTION =====")
print(c2["Speed_Category"].value_counts(dropna=False))

moving = c2[
    c2["Speed_Category"].isin(["Slow", "Moderate", "Fast"])
]

stopped = c2[
    c2["Speed_Category"] == "Stopped"
]

other = c2[
    ~c2["Speed_Category"].isin(
        ["Slow", "Moderate", "Fast", "Stopped"]
    )
]

print("\nMoving:", len(moving))
print("Stopped:", len(stopped))
print("Other / Missing:", len(other))

print("\n===== 4. KPI CALCULATION =====")

v31 = c2[c2["VesselType"] == 31.0]

v31_moving = v31[
    v31["Speed_Category"].isin(["Slow", "Moderate", "Fast"])
]

kpi1 = len(moving) / total * 100
kpi2 = v31_moving["SOG"].mean()
kpi3 = len(stopped) / total * 100
kpi4 = moving["ETA_hours"].median()
kpi5 = c2["dist_km"].mean()
kpi6 = len(v31) / total * 100

print(f"KPI 1 - Fleet Movement Activity Rate: {kpi1:.2f}%")
print(f"KPI 2 - Average Vessel Operating Speed: {kpi2:.2f} knots")
print(f"KPI 3 - Fleet Stopped Activity Ratio: {kpi3:.2f}%")
print(f"KPI 4 - Estimated Transit Duration: {kpi4:.2f} hours")
print(f"KPI 5 - Average Destination Distance: {kpi5:.2f} km")
print(f"KPI 6 - Offshore Logistics Fleet Concentration: {kpi6:.2f}%")

print("\n===== 5. CATEGORY VALIDATION =====")

classified = len(moving) + len(stopped)

print("Total observations:", total)
print("Moving + Stopped:", classified)
print("Other / Missing:", len(other))
print("Moving + Stopped percentage:", f"{classified / total * 100:.2f}%")

print("\n===== 6. VESSEL TYPE 31 VALIDATION =====")

print("Total VesselType 31 observations:", len(v31))
print("VesselType 31 Moving observations:", len(v31_moving))
print("VesselType 31 share:", f"{kpi6:.2f}%")
print("VesselType 31 Moving mean SOG:",
      f"{v31_moving['SOG'].mean():.2f} knots")

print("\n===== 7. ETA VALIDATION =====")

eta_moving = moving["ETA_hours"]

eta_at_cap = np.isclose(eta_moving, 72.0)

print("Moving observations:", len(eta_moving))
print("ETA exactly 72 hours:", int(eta_at_cap.sum()))
print("ETA at 72-hour cap:",
      f"{eta_at_cap.mean() * 100:.2f}%")
print("Median ETA including cap:",
      f"{eta_moving.median():.6f} hours")
print("Median ETA excluding cap:",
      f"{eta_moving[eta_moving < 72.0].median():.6f} hours")

print("\n===== 8. DISTANCE VALIDATION =====")

print("Mean dist_km:", c2["dist_km"].mean())
print("Median dist_km:", c2["dist_km"].median())
print("Unique destination latitude:", c2["dest_lat"].unique())
print("Unique destination longitude:", c2["dest_lon"].unique())

print("\n===== 9. MISSING VALUE CHECK =====")

for col in required:
    print(f"{col}: {c2[col].isna().sum()}")

print("\n===== 10. FINAL VALIDATION =====")

print("KPI 1 + KPI 3:", f"{kpi1 + kpi3:.2f}%")
print("KPI 1 + KPI 3 equals 100%:",
      np.isclose(kpi1 + kpi3, 100.0))

print("Moving + Stopped equals total:",
      classified == total)

print("No unclassified observations:",
      len(other) == 0)

print("\n" + "=" * 65)
print("AIS KPI VALIDATION COMPLETED")
print("=" * 65)
