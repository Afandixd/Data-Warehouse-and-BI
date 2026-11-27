# Laporan EDA: Dataset Pelacakan Armada Kapal AIS (`processed_AIS_dataset.csv`)
**Proyek**: Offshore Supply Logistics Performance Analysis  
**Tahap**: EDA Karakteristik Armada Kapal, Kecepatan, Kluster Spasial, dan 6 KPI Logistik (Revisi Konsistensi KPI)  
**Tanggal Eksekusi**: 2026-11-26  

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
  * `IMO`: 502,446 kosong (**45.72%**) — wajar karena kapal tunda dan *workboat* di bawah 300 GT tidak wajib memiliki nomor IMO.
  * `CallSign`: 122,343 kosong (**11.13%**).
  * `VesselName`: 2,465 kosong (**0.22%**).
  * `TransceiverClass`: 1 kosong (**0.00%**).
  * **24 kolom operasional lainnya 100% lengkap (0 missing value)**.
* **Duplikasi**:
  * Terdapat **29 baris duplikat persis**.
  * Terdapat **78 baris duplikat kombinasi `(MMSI, BaseDateTime)`**.
* **Validitas Geografis & Kinematika**:
  * Koordinat `LAT` [0.4608 s/d 50.1069] dan `LON` [-160.6010 s/d -9.0000] 100% valid.
  * Kecepatan `SOG`: Rentang 0 s/d 102.3 knots (hanya 3,350 ping / 0.3% memiliki SOG > 40 kn).
  * `ETA_hours`: Dibatasi maksimum **72.0 jam (4,320 menit)** pada 72.5% baris karena kapal berhenti (`SOG ≈ 0`).

---

## 3. Analisis Jenis Kapal (*VesselType*) & Kluster 2 (Teluk Meksiko)

* **Dominasi Nasional**: `VesselType 31.0` (*Towing, Workboats, and Offshore Supply Vessels / OSV*) menempati peringkat ke-1 dengan **400,328 rekaman (36.43%)**.
* **Fokus Area Analisis (Cluster 2 — Gulf of Mexico)**:
  * Koordinat Pusat: `dest_lat = 29.4809`, `dest_lon = -92.2121` (Offshore Louisiana).
  * Jumlah Ping: **434,111 rekaman (39.50% dari seluruh dataset)**.
  * Kapal Unik: **3,513 MMSI**.
  * Dominasi `VesselType 31.0`: **239,257 rekaman (55.11%)**.

---

## 4. Dinamika Operasional & Koreksi Konsistensi `Speed_Category`

Pada versi awal EDA, KPI 1 menggunakan filter `SOG > 1.0`, sedangkan KPI 3 menggunakan `Speed_Category == 'Stopped'`. Hal tersebut menyebabkan tumpang tindih 7,686 ping (`SOG` 1.1–2.0 knots masuk kategori `Stopped`), sehingga total persentase mencapai 101.77%.

**Perbaikan**: Kedua KPI kini menggunakan dasar atribut `Speed_Category` secara konsisten (*mutually exclusive & collectively exhaustive*, total = **100.00%**):

| `Speed_Category` | Rentang `SOG` | Jumlah Ping (Cluster 2) | Persentase | Kelompok KPI |
| :--- | :--- | :---: | :---: | :--- |
| **Stopped** | 0.0 – 2.0 knots | 337,185 | **77.67%** | **KPI 3 (Stopped Ping Ratio)** |
| **Slow** | 2.1 – 6.0 knots | 47,050 | **10.84%** | **KPI 1 (Moving Activity Rate)** |
| **Moderate** | 6.1 – 15.0 knots | 39,727 | **9.15%** | **KPI 1 (Moving Activity Rate)** |
| **Fast** | > 15.0 knots | 10,149 | **2.34%** | **KPI 1 (Moving Activity Rate)** |
| **TOTAL** | | **434,111** | **100.00%** | **22.33% Moving + 77.67% Stopped** |

---

## 5. Formulasi & Hasil 6 KPI Logistik Offshore (Terkoreksi)

| KPI | Nama Indikator Kinerja | Formula Matematis Berbasis Data | Nilai Aktual (Cluster 2) | Makna Analisis DWBI |
| :---: | :--- | :--- | :---: | :--- |
| **KPI 1** | **Moving Activity Rate** | `(Non-Stopped Pings / Total Pings) * 100` | **22.33%** | Proporsi aktivitas pergerakan kapal (96,926 ping dari 434,111). |
| **KPI 2** | **Average Operational Speed** | `Mean(SOG)` kapal Tipe 31 berstatus Non-Stopped | **5.70 knots** | Karakteristik kecepatan operasional kapal Tipe 31 yang aktif berlayar. |
| **KPI 3** | **Stopped Ping Ratio** | `(Stopped Pings / Total Pings) * 100` | **77.67%** | Dominasi rekaman kapal dalam status berhenti (337,185 ping). |
| **KPI 4** | **Median Estimated Transit Duration** | `Median(ETA_hours)` kapal Non-Stopped | **18.79 jam** | Estimasi durasi perjalanan menuju pusat kluster berdasarkan ETA dataset. |
| **KPI 5** | **Average Hub Distance** | `Mean(dist_km)` seluruh ping Cluster 2 | **249.68 km** | Rata-rata jarak geografis kapal terhadap titik pusat kluster. |
| **KPI 6** | **Offshore Fleet Intensity**| `(Pings Tipe 31 / Total Pings) * 100` | **55.11%** | Konsentrasi aktivitas AIS kapal Tipe 31 pada Cluster 2. |

---

## 6. Batasan Data (*Crucial Limitations*)

> [!CAUTION]
> 1. **AIS Hanya Merekam Telemetri Pergerakan**: Tidak membuktikan jenis muatan, kontrak pengiriman, aktivitas bongkar muat, atau jadwal aktual.
> 2. **Bukan Bukti On-Time Delivery**: Estimasi ETA pada KPI 4 adalah kalkulasi kinematik jarak/kecepatan, bukan bukti pemenuhan SLA pengiriman barang.
> 3. **Cakupan Waktu 1 Hari**: Data AIS hanya merekam 31 Maret 2022 (24 jam UTC), sehingga tidak merepresentasikan tren musiman/tahunan.
> 4. **Integrasi Spasial dengan BOEM**: Tidak terdapat kolom `LEASE_NUMBER` di AIS; penggabungan dengan BOEM harus dilakukan melalui pendekatan spasial (kedekatan koordinat/buffer/grid).

---

## 7. Berkas & Visualisasi yang Dihasilkan

* `scripts/eda_ais_dataset.py`
* `reports/eda_ais_metrics.json`
* `reports/ais_clusters_summary.csv`
* `reports/ais_cluster2_moving_statistics.csv`
* `reports/figures/12_ais_vessel_types_overall_vs_cluster2.png` s/d `15_ais_kpi_dashboard_metrics.png`
