# Data Warehouse and Business Intelligence — PT Batam Aero Technic

## Tujuan Proyek

Proyek ini merancang solusi pengelolaan data terintegrasi untuk mendukung analisis kinerja logistik offshore pada studi kasus PT Batam Aero Technic. Topik analisis menggunakan *Offshore Supply Logistics Performance Analysis in Gulf of Mexico*, dengan mengolah data telemetri AIS dan data produksi offshore BOEM sebagai konteks aktivitas produksi.

Analisis AIS menggambarkan observasi pergerakan kapal per timestamp, bukan transaksi pengiriman aktual. Data BOEM menggambarkan produksi minyak dan gas, bukan pengukuran langsung permintaan logistik. Hubungan spasial AIS–BOEM tidak diasumsikan karena file batas lease spasial tidak tersedia pada proyek ini.

## Status Implementasi

| Komponen | Status |
|---|---|
| Extract dataset AIS dan BOEM | Diimplementasikan pada script EDA |
| Transformasi, agregasi, dan validasi | Diimplementasikan pada lima script di `scripts/` |
| Ekspor hasil analisis | Diimplementasikan: CSV, JSON, dan PNG di `reports/` |
| Rancangan fact dan dimension | Didokumentasikan sebagai rancangan konseptual |
| Database fisik, DDL, dan loading ke DBMS | **Belum diimplementasikan** |
| Status tahap Load ETL | **PARTIAL** — artefak file dihasilkan, belum ada pemuatan ke database |

## Dataset

Dataset mentah tidak disertakan dalam repository/arsip ini. Tempatkan file berikut pada struktur direktori yang dijelaskan di bagian Setup.

| Dataset | File |
|---|---|
| Telemetri AIS | `processed_AIS_dataset.csv` |
| Produksi bulanan BOEM | `mv_productiondata.txt` |
| Master kedalaman air BOEM | `mv_production_waterdepth.txt` |
| Ringkasan produksi tahunan overall | `mv_productionsum.txt` |
| Ringkasan produksi tahunan deepwater | `mv_productionsumwd.txt` |

Data produksi bulanan mencakup 1947–2026, sedangkan ringkasan tahunan overall dan deepwater mencakup 1985–2023. Rekonsiliasi hanya dilakukan pada periode yang beririsan.

## Struktur Folder

```text
.
├── AGENTS.md
├── README.md
├── requirements.txt
├── docs/
│   ├── MASTER_CONTEXT.md
│   └── BAB_IV_IMPLEMENTASI_ETL.md
├── scripts/
│   ├── eda_ais_dataset.py
│   ├── eda_ais_eta_distribution.py
│   ├── eda_boem_production.py
│   ├── eda_boem_productionsum.py
│   └── eda_boem_waterdepth.py
├── audit_ais_kpi.py
└── reports/
    ├── *.md
    ├── *.json
    ├── *.csv
    └── figures/*.png
```

## Setup

Buat dan aktifkan virtual environment, lalu pasang dependensi:

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Tempatkan data mentah pada direktori berikut:

```text
data/raw/ais/processed_AIS_dataset.csv
data/raw/boem/mv_productiondata.txt
data/raw/boem/mv_production_waterdepth.txt
data/raw/boem/mv_productionsum.txt
data/raw/boem/mv_productionsumwd.txt
```

Direktori `data/raw/` merupakan lokasi utama dataset. Lima script EDA mencari file di direktori tersebut dan menggunakan salinan di root proyek sebagai fallback. Apabila kedua salinan tersedia, script tertentu juga memeriksa kesamaan file melalui checksum. Khusus `audit_ais_kpi.py`, dataset AIS wajib tersedia di `data/raw/ais/processed_AIS_dataset.csv`. Jangan mengubah file mentah.

Pentaho ETL Output

File hasil proses ETL menggunakan Pentaho Data Integration dapat diunduh melalui tautan Google Drive berikut:

[Download Output Pentaho](https://drive.google.com/file/d/1K6Cey3_Ws9sA0OEgMlC2wdP1qoEOklul/view?usp=sharing)

Setelah diunduh, ekstrak atau tempatkan seluruh file output ke dalam folder pentaho/output/ pada direktori proyek.

File output meliputi:

ais_cluster2.csv

ais_stopped.csv

ais_moving.csv

boem_production.csv

boem_waterdepth.csv

## Script Utama

Jalankan dari root proyek dengan Python pada virtual environment:

```bash
python scripts/eda_ais_dataset.py
python scripts/eda_ais_eta_distribution.py
python scripts/eda_boem_production.py
python scripts/eda_boem_productionsum.py
python scripts/eda_boem_waterdepth.py
```

Fungsi masing-masing script:

- `eda_ais_dataset.py`: pemeriksaan data AIS, filter Cluster 2, klasifikasi kategori kecepatan, KPI AIS, dan visualisasi.
- `eda_ais_eta_distribution.py`: distribusi ETA, evaluasi nilai yang mencapai batas 72 jam, serta perbandingan subset Moving dan Stopped.
- `eda_boem_production.py`: pemeriksaan dan agregasi produksi bulanan, pembentukan `TOTAL_GAS_PROD` dan `TOTAL_LIQUIDS`, serta audit baris tanpa `LEASE_NUMBER`.
- `eda_boem_productionsum.py`: analisis ringkasan produksi tahunan overall/deepwater dan rekonsiliasi dengan agregasi data bulanan.
- `eda_boem_waterdepth.py`: kategorisasi kedalaman air, pencocokan lease produksi dengan master water depth, dan agregasi produksi berdasarkan kategori kedalaman.

`audit_ais_kpi.py` merupakan script tambahan untuk menghitung ulang KPI AIS secara independen dari dataset sumber. Jalankan dari root proyek setelah dataset AIS tersedia:

```bash
python audit_ais_kpi.py
```

## KPI AIS Acuan

Nilai berikut berasal dari artefak output yang disertakan dan definisi yang diterapkan oleh script:

| KPI | Nilai |
|---|---:|
| Fleet Movement Activity Rate | 22,33% |
| Average Vessel Operating Speed | 5,70 knots |
| Fleet Stopped Activity Ratio | 77,67% |
| Estimated Transit Duration | 18,79 hours |
| Average Destination Distance | 249,68 km |
| Offshore Logistics Fleet Concentration | 55,11% |

KPI 1 dihitung dari observasi kategori `Slow`, `Moderate`, dan `Fast` dibagi seluruh observasi Cluster 2. KPI 2 adalah rata-rata SOG observasi Moving dengan `VesselType == 31.0`. KPI 3 adalah proporsi kategori `Stopped`. KPI 4 adalah median ETA observasi Moving Cluster 2, dengan nilai 72 jam tetap disertakan. KPI 5 adalah rata-rata `dist_km` terhadap pusat Cluster 2 (29.48085803, -92.21208294). KPI 6 adalah proporsi observasi `VesselType == 31.0` di Cluster 2, bukan persentase kapal unik atau ukuran armada aktual.

## Output

Hasil pemrosesan disimpan pada `reports/`, antara lain:

- JSON metrik: `eda_ais_metrics.json`, `eda_eta_metrics.json`, `eda_boem_production_metrics.json`, `eda_productionsum_metrics.json`, dan `eda_waterdepth_metrics.json`.
- CSV ringkasan: statistik pergerakan AIS, ringkasan kluster, rekonsiliasi produksi, produksi menurut kategori kedalaman, daftar lease tidak cocok, dan agregasi tahunan.
- Markdown: laporan EDA dan laporan audit tersimpan di `reports/`. Dokumentasi BAB IV tersimpan di `docs/BAB_IV_IMPLEMENTASI_ETL.md`.
- PNG: visualisasi pada `reports/figures/`.

## Batasan dan Catatan Data Quality

1. AIS adalah data observasi kapal pada timestamp tertentu; data ini tidak membuktikan jumlah pengiriman, volume barang, ketepatan waktu pengiriman aktual, atau aktivitas bongkar muat.
2. `VesselType == 31.0` dipertahankan sebagai kode numerik. Tidak diasumsikan sebagai OSV/PSV tanpa referensi otoritatif.
3. `dist_km` adalah jarak koordinat kapal ke pusat Cluster 2, bukan jarak pelayaran aktual atau jarak ke pelabuhan.
4. ETA dibatasi maksimal 72 jam dalam data yang dianalisis. Nilai ini merupakan batas pemrosesan/analisis, bukan ETA aktual seluruh kapal.
5. Pemeriksaan AIS menemukan 29 exact duplicate rows dan 78 duplicate pairs pada grain `(MMSI, BaseDateTime)`. Keduanya teridentifikasi; paket ini tidak menyatakan bahwa seluruh duplikasi telah dihapus.
6. Sebanyak 19 baris produksi bulanan tidak memiliki `LEASE_NUMBER` dan dikeluarkan dari dataset bersih. Volume yang tercatat pada baris tersebut adalah 1.759.624 STB oil, 1.932.628 MCF total gas (GWG + OWG), dan 37.098 BBL water.
7. Kategori kedalaman (<656 ft, 656–<3.281 ft, dan ≥3.281 ft) merupakan kategori yang digunakan dalam penelitian, bukan klaim standar hukum/regulasi.
8. Deepwater merupakan subset dari overall production; keduanya tidak boleh dijumlahkan sebagai total produksi.
9. Tidak tersedia spatial lease boundary yang memadai untuk menghubungkan observasi AIS dengan lease BOEM secara langsung.
10. Rancangan star schema pada dokumentasi belum diwujudkan sebagai tabel fisik. Belum tersedia DDL yang dijalankan, DBMS yang terisi, atau proses bulk loading.

## Validasi

Pemeriksaan sintaks dapat dilakukan tanpa dataset mentah:

```bash
python -m py_compile scripts/*.py audit_ais_kpi.py
```

Untuk menguji ulang angka dan menghasilkan kembali artefak, seluruh dataset mentah dan dependensi harus tersedia. Angka dalam laporan harus selalu direkonsiliasi dengan output terbaru dari script, bukan disalin dari catatan lama.
