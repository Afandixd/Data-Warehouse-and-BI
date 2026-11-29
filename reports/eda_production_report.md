# Laporan EDA: Dataset Produksi Bulanan BOEM (`mv_productiondata.txt`)
**Proyek**: Offshore Supply Logistics Performance Analysis  
**Tahap**: EDA Dataset Transaksional Produksi Migas  
**Tanggal Eksekusi**: 2026-11-29  

---

## 1. Validasi Integritas File & Struktur Dataset

| Parameter | File Original (Root) | File Raw Copy (`data/raw/boem/`) | Status Integritas |
| :--- | :--- | :--- | :--- |
| **Path** | `mv_productiondata.txt` | `data/raw/boem/mv_productiondata.txt` | Valid |
| **Ukuran** | 55,575,857 bytes (~53.00 MB) | 55,575,857 bytes (~53.00 MB) | Cocok 100% |
| **MD5 Hash** | `60e511d83f62fed71841f9529aeadfca` | `60e511d83f62fed71841f9529aeadfca` | Identik (Byte-for-byte) |
| **Total Baris** | 873,081 baris data | 873,081 baris data | Cocok 100% |
| **Jumlah Kolom**| 10 kolom | 10 kolom | Cocok 100% |

### Kamus Kolom & Tipe Data
1. `LEASE_NUMBER` (Object/String): Nomor identifikasi unik blok sewa offshore OCS.
2. `PROD_MONTH` (Int64): Bulan produksi (1 - 12).
3. `PROD_YEAR` (Int64): Tahun produksi (1947 - 2026).
4. `LEASE_OIL_PROD` (Float64/Int64): Volume produksi minyak bumi (Stock Tank Barrels / STB).
5. `LEASE_GWG_PROD` (Float64/Int64): Volume gas dari sumur gas / Gas-Well Gas (Thousand Cubic Feet / MCF).
6. `LEASE_CONDN_PROD` (Float64/Int64): Volume kondensat (BBL).
7. `LEASE_OWG_PROD` (Float64/Int64): Volume gas ikutan dari sumur minyak / Oil-Well Gas (MCF).
8. `LEASE_WTR_PROD` (Float64/Int64): Volume air terproduksi / Produced Water (BBL).
9. `LEASE_PROD_COMP` (Int64): Jumlah penyelesaian sumur produktif (*producing completions*).
10. `TRIM_LEASE_NUM` (Object/String): Nomor sewa tanpa whitespace.

---

## 2. Kualitas Data: Missing Values, Duplikasi, dan Validitas

* **Missing Values**:
  * `LEASE_NUMBER` dan `TRIM_LEASE_NUM` memiliki **19 baris kosong** (0.002% dari total data).
  * Dampak volume produksi dari 19 baris tanpa nomor lease: 1.759.624 STB minyak (0,0074% dari total) dan 1.932.628 MCF gas (0,0010% dari total). Baris ini disisihkan pada dataset bersih (873.062 baris).
  * 8 kolom lainnya memiliki **0 missing values** (100% lengkap).
* **Duplikasi Baris**:
  * **0 baris duplikat persis** (*exact duplicate*).
  * **0 baris duplikat pada Business Key** `(LEASE_NUMBER, PROD_YEAR, PROD_MONTH)`. Hal ini membuktikan kombinasi ketiga atribut ini valid dijadikan *Natural Composite Primary Key* pada perancangan Data Warehouse.
* **Validitas Nilai**:
  * Nilai bulan (`PROD_MONTH`) 100% valid berada pada rentang 1 hingga 12 (0 anomali).
  * Nilai numerik produksi tidak memiliki angka negatif (0 anomali nilai minus).
  * Nilai nol (*zero hydrocarbon production*): 119.655 baris (13.71%) mencatat nilai 0 untuk produksi minyak dan gas, merepresentasikan fasilitas/lease yang sedang dalam status *shut-in*, perawatan, atau belum mengalirkan fluida pada bulan bersangkutan.

---

## 3. Analisis Statistik Deskriptif (Dataset Bersih)

| Metrik | `LEASE_OIL_PROD` (STB) | `TOTAL_GAS_PROD` (MCF) | `LEASE_WTR_PROD` (BBL) | `TOTAL_LIQUIDS` (STB) | `LEASE_PROD_COMP` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Rata-rata** | 27,187.84 | 224,998.02 | 28,595.50 | 30,436.56 | 4.43 |
| **Standar Deviasi** | 123,240.04 | 544,345.76 | 73,574.37 | 125,717.50 | 7.96 |
| **Nilai Minimum** | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| **Median (50%)** | 0.0 | 54,394.00 | 2,240.00 | 1,529.00 | 2.0 |
| **Nilai Maksimum** | 5,197,166.0 | 16,166,102.0 | 4,098,843.0 | 5,197,166.0 | 171.0 |

*Catatan: Distribusi produksi bersifat sangat *right-skewed* (positif skewness tinggi). Sebagian besar volume produksi didorong oleh sejumlah kecil fasilitas megastruktur offshore.*

---

## 4. Tren Produksi & Implikasi Terhadap Logistik Maritim

1. **Evolusi Komoditas**:
   * **Puncak Produksi Gas**: Terjadi pada tahun **1997** sebesar **5,260.93 Juta MCF**, kemudian mengalami penurunan seiring penuaan reservoir dangkal.
   * **Puncak Produksi Minyak**: Tahun penuh terakhir dengan produksi tertinggi tercatat pada **2025** sebesar **700.99 Juta STB** (pada data bersih), didorong oleh operasi platform perairan dalam (*deepwater*).
   * **Data Tahun 2026**: Dataset memuat data parsial 10 bulan (Januari–Oktober 2026) dengan volume minyak 524.24 Juta STB, sehingga tidak dapat diperbandingkan langsung sebagai penurunan tahunan tanpa penyesuaian periode.
   * **Puncak Produced Water**: Terjadi pada tahun **2003** (642.23 Juta BBL).
2. **Korelasi Kontekstual Terhadap Aktivitas Logistik Maritim**:
   * Walaupun jumlah lease aktif menurun dari puncaknya (sekitar >1,500 lease pada dekade 1990-an menjadi ~550 lease aktif pada 2024–2026), volume minyak yang diproduksi tetap berada pada tingkat tinggi.
   * Hal ini mencerminkan konsolidasi operasional ke platform skala besar di perairan dalam yang membutuhkan dukungan logistik maritim terencana dan andal dari fasilitas pendukung di pesisir pantai.

---

## 5. Top 10 Lease Berdasarkan Produksi Minyak Kumulatif

| Rank | `LEASE_NUMBER` | Kumulatif Minyak (STB) | Kumulatif Gas (MCF) | Rentang Aktif | Total Bulan Aktif |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | `G07963` | 673,703,294 | 734,274,132 | 1996 – 2026 | 367 bulan |
| **2** | `G15607` | 544,828,718 | 382,651,339 | 2006 – 2026 | 245 bulan |
| **3** | `G20082` | 451,651,818 | 330,258,724 | 2004 – 2026 | 238 bulan |
| **4** | `G14658` | 395,243,485 | 268,188,235 | 2004 – 2026 | 262 bulan |
| **5** | `G05868` | 274,239,567 | 393,710,921 | 1999 – 2026 | 332 bulan |
| **6** | `G15610` | 241,908,913 | 75,019,497 | 2005 – 2026 | 260 bulan |
| **7** | `G21245` | 227,860,495 | 55,040,438 | 2012 – 2026 | 151 bulan |
| **8** | `G17565` | 204,585,468 | 319,188,815 | 2009 – 2026 | 209 bulan |
| **9** | `G20084` | 202,092,809 | 82,175,505 | 2008 – 2026 | 213 bulan |
| **10**| ` 00031` | 191,360,792 | 254,792,734 | 1949 – 2023 | 810 bulan |

---

## 6. Output & Visualisasi yang Telah Dihasilkan

Grafik resolusi tinggi (300 DPI) telah tersimpan di direktori `reports/figures/`:
1. `reports/figures/01_annual_production_trends.png`: Tren tahunan 4 fluida (Minyak, Gas, Air Terproduksi, Kondensat) periode 1980–2025.
2. `reports/figures/02_active_leases_vs_production.png`: Perbandingan jumlah lease aktif vs. volume produksi minyak tahunan (1980–2025).
3. `reports/figures/04_top10_oil_producing_leases.png`: Diagram batang Top 10 lease berdasarkan produksi minyak kumulatif.
4. `reports/annual_production_summary.csv` & `reports/top10_oil_producing_leases.csv`.
5. `reports/eda_boem_production_metrics.json`.
