# Laporan EDA: Dataset Pelacakan Armada Kapal AIS (`processed_AIS_dataset.csv`)
**Proyek**: Offshore Supply Logistics Performance Analysis  
**Tahap**: EDA Karakteristik Armada Kapal, Kecepatan, Kluster Spasial, dan 6 KPI Logistik Resmi (Tervalidasi 100%)  
**Tanggal Eksekusi**: 2026-11-29  

---

## 1. Validasi Integritas File & Struktur Dataset

| Parameter | File Original (Root) | File Raw Copy (`data/raw/ais/`) | Status Integritas |
| :--- | :--- | :--- | :--- |
| **Path** | `processed_AIS_dataset.csv` | `data/raw/ais/processed_AIS_dataset.csv` | Valid |
| **Ukuran** | 241,343,614 bytes (~230.16 MB) | 241,343,614 bytes (~230.16 MB) | Cocok 100% |
| **MD5 Hash** | `0e6965ccc07473019b474c767702841a` | `0e6965ccc07473019b474c767702841a` | Identik (Byte-for-byte) |
| **Total Baris** | 1,098,966 baris data | 1,098,966 baris data | Cocok 100% |
| **Jumlah Kolom**| 28 kolom | 28 kolom | Cocok 100% |
| **Rentang Waktu**| 31 Maret 2022 (00:00:00 s/d 23:59:59 UTC) | 1 Hari Penuh Pelacakan | Valid |

---

## 2. Kualitas Data: Missing Values, Duplikasi, dan Validitas

* **Missing Values**:
  * `IMO`: 502,446 kosong (**45.72%**) — wajar karena kapal tunda dan perahu kerja di bawah 300 GT tidak wajib memiliki nomor IMO.
  * `CallSign`: 122,343 kosong (**11.13%**).
  * `VesselName`: 2,465 kosong (**0.22%**).
  * `TransceiverClass`: 1 kosong (**0.00%**).
  * **24 kolom operasional lainnya 100% lengkap (0 missing value)**.
* **Duplikasi**:
  * Terdapat **29 baris duplikat persis**.
  * Terdapat **78 baris duplikat kombinasi `(MMSI, BaseDateTime)`**.
* **Validitas Geografis & Kinematika**:
  * Koordinat `LAT` [0.4608 s/d 50.1069] dan `LON` [-160.6010 s/d -9.0000] 100% valid.
  * Kecepatan `SOG`: Rentang 0 s/d 102.3 knots (hanya 3,350 ping / 0.30% memiliki SOG > 40 kn).
  * `ETA_hours`: Dibatasi maksimum **72.0 jam (4,320 menit)** pada 72.51% baris secara nasional karena kapal berhenti (`SOG ≈ 0`).

---

## 3. Analisis Jenis Kapal (*VesselType*) & Kluster 2 (Teluk Meksiko)

* **Distribusi VesselType**: Observasi dengan `VesselType 31.0` menempati peringkat ke-1 skala nasional dengan **400,328 rekaman (36.43%)**.
  * *Catatan Metodologis*: Kode numerik 31.0 diperlakukan secara objektif sesuai data transponder AIS tanpa spekulasi identifikasi fungsional definitif sebagai OSV/PSV.
* **Fokus Area Analisis (Cluster 2 — Gulf of Mexico)**:
  * Koordinat Pusat: `dest_lat = 29.48085803`, `dest_lon = -92.21208294` (Offshore Louisiana).
  * Jumlah Ping: **434,111 rekaman (39.50% dari seluruh dataset)**.
  * Kapal Unik: **3,513 MMSI**.
  * Dominasi Observasi `VesselType 31.0`: **239,257 rekaman (55.11%)**.
  * Observasi Moving dengan `VesselType 31.0`: **56,568 rekaman**.

---

## 4. Dinamika Operasional & Klasifikasi `Speed_Category`

Klasifikasi pergerakan kapal didasarkan pada atribut `Speed_Category` secara konsisten (*mutually exclusive & collectively exhaustive*, total = **100.00%**):

| `Speed_Category` | Rentang `SOG` | Jumlah Ping (Cluster 2) | Persentase | Kelompok Status |
| :--- | :--- | :---: | :---: | :--- |
| **Stopped** | 0.0 – 2.0 knots | 337,185 | **77.67%** | **Stopped (Dasar KPI 3)** |
| **Slow** | 2.1 – 6.0 knots | 47,050 | **10.84%** | **Moving (Dasar KPI 1)** |
| **Moderate** | 6.1 – 15.0 knots | 39,727 | **9.15%** | **Moving (Dasar KPI 1)** |
| **Fast** | > 15.0 knots | 10,149 | **2.34%** | **Moving (Dasar KPI 1)** |
| **TOTAL** | | **434,111** | **100.00%** | **22.33% Moving + 77.67% Stopped** |

---

## 5. Formulasi & Hasil 6 KPI Logistik Offshore Resmi

| No | Nama Resmi KPI | Formula Matematis Berbasis Data | Nilai Aktual (Cluster 2) | Makna Analisis DWBI |
| :---: | :--- | :--- | :---: | :--- |
| **KPI 1** | **Fleet Movement Activity Rate** | `(Moving Pings / Total Pings) * 100` | **22.33%** | Proporsi aktivitas pergerakan kapal (96,926 ping bergerak dari 434,111 total ping). |
| **KPI 2** | **Average Vessel Operating Speed** | `Mean(SOG)` observasi Moving dengan `VesselType == 31.0` | **5.70 knots** | Rata-rata kecepatan operasional kapal tipe 31 yang sedang bergerak di Kluster 2. |
| **KPI 3** | **Fleet Stopped Activity Ratio** | `(Stopped Pings / Total Pings) * 100` | **77.67%** | Proporsi observasi kapal dalam status berhenti/sandar (337,185 ping dari 434,111 total ping). |
| **KPI 4** | **Estimated Transit Duration** | `Median(ETA_hours)` observasi Moving Kluster 2 | **18.79 jam** | Estimasi median waktu tempuh kapal bergerak menuju titik referensi kluster (termasuk 1.61% plafon 72 jam). |
| **KPI 5** | **Average Destination Distance** | `Mean(dist_km)` seluruh observasi Kluster 2 | **249.68 km** | Rata-rata jarak lurus posisi kapal terhadap titik koordinat pusat Kluster 2. |
| **KPI 6** | **Offshore Logistics Fleet Concentration** | `(Pings VesselType 31 / Total Pings) * 100` | **55.11%** | Konsentrasi observasi AIS dari kapal berkode `VesselType 31.0` pada Kluster 2. |

> [!NOTE]
> **Validasi Konsistensi Denominator**:  
> `KPI 1 (22.33%) + KPI 3 (77.67%) = 100.00%`.  
> Seluruh 434.111 observasi Kluster 2 terklasifikasi secara lengkap tanpa data hilang atau unclassified.

---

## 6. Batasan Data (*Crucial Limitations*)

> [!CAUTION]
> 1. **AIS Hanya Merekam Telemetri Pergerakan**: Tidak membuktikan jenis muatan, kontrak pengiriman, aktivitas bongkar muat, atau jadwal aktual kargo.
> 2. **Bukan Bukti On-Time Delivery**: Estimasi ETA pada KPI 4 adalah kalkulasi estimasi transit kinematik, bukan bukti pemenuhan SLA pengiriman barang.
> 3. **Cakupan Waktu 1 Hari**: Data AIS hanya merekam 31 Maret 2022 (24 jam UTC), sehingga tidak merepresentasikan tren musiman/tahunan.
> 4. **Integrasi Spasial dengan BOEM**: Tidak terdapat kolom `LEASE_NUMBER` di AIS; penggabungan dengan BOEM hanya dapat dilakukan melalui pendekatan spasial koordinat/buffer geografis.

---

## 7. Berkas & Visualisasi yang Dihasilkan

* `scripts/eda_ais_dataset.py`
* `scripts/eda_ais_eta_distribution.py`
* `audit_ais_kpi.py`
* `reports/eda_ais_metrics.json`
* `reports/eda_eta_metrics.json`
* `reports/ais_clusters_summary.csv`
* `reports/ais_cluster2_moving_statistics.csv`
* `reports/figures/12_ais_vessel_types_overall_vs_cluster2.png` s/d `16_ais_eta_hours_distribution.png`
