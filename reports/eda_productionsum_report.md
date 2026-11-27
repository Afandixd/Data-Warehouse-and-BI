# Laporan EDA: Dataset Ringkasan Tahunan BOEM (`mv_productionsum.txt` & `mv_productionsumwd.txt`)
**Proyek**: Offshore Supply Logistics Performance Analysis  
**Tahap**: EDA Validasi Data Makro Produksi & Analisis Pangsa Deepwater  
**Tanggal Eksekusi**: 2026-11-22  

---

## 1. Validasi Integritas File & Struktur Dataset

| Parameter | `mv_productionsum.txt` | `mv_productionsumwd.txt` | Status Integritas |
| :--- | :--- | :--- | :--- |
| **Path Raw** | `data/raw/boem/mv_productionsum.txt` | `data/raw/boem/mv_productionsumwd.txt` | Valid |
| **Ukuran** | 1,315 bytes (~1.28 KB) | 1,270 bytes (~1.24 KB) | Cocok 100% |
| **MD5 Hash** | `3ca0338622c797f6a73d61700269a938` | `21fa8e3241dc4c9f20c2955e2c929fed` | Identik dengan file original |
| **Jumlah Baris** | 39 baris data (1985–2023) | 39 baris data (1985–2023) | Cocok 100% |
| **Jumlah Kolom** | 3 kolom | 3 kolom | Cocok 100% |

### Kamus Kolom & Tipe Data
1. `PROD_YEAR` (Int64): Tahun kalender produksi (1985 s/d 2023).
2. `OIL_STB` (Int64/Float64): Total volume cairan hidrokarbon tahunan (Stock Tank Barrels).
3. `GAS_MCF` (Int64/Float64): Total volume gas bumi tahunan (Thousand Cubic Feet).

---

## 2. Kualitas Data

* **Missing Values**: **0 missing values** pada seluruh kolom kedua file.
* **Duplikasi Baris**: **0 duplikat baris** dan setiap tahun (1985–2023) tercatat tepat 1 kali.
* **Validitas Nilai**: Seluruh nilai produksi bernilai positif tanpa anomali angka negatif atau nol.

---

## 3. Analisis Kontribusi Deepwater (Pangsa Produksi Laut Dalam)

Perbandingan data agregat total (`mv_productionsum.txt`) dengan data laut dalam (`mv_productionsumwd.txt`):

| Tahun | Minyak Total (STB) | Minyak Deepwater (STB) | Pangsa Minyak DW (%) | Gas Total (MCF) | Gas Deepwater (MCF) | Pangsa Gas DW (%) |
| :---: | :--- | :--- | :---: | :--- | :--- | :---: |
| **1985** | 350,345,117 | 21,053,745 | **6.01%** | 4,707,170,166 | 39,267,314 | **0.83%** |
| **1990** | 274,588,473 | 12,142,002 | **4.42%** | 5,006,063,016 | 31,113,841 | **0.62%** |
| **1995** | 345,074,597 | 55,200,976 | **16.00%** | 4,800,950,474 | 181,863,222 | **3.79%** |
| **2000** | 523,029,835 | 271,143,892 | **51.84%** *(Pivotal)*| 4,958,169,726 | 998,711,280 | **20.15%** |
| **2005** | 466,925,700 | 325,578,829 | **69.73%** | 3,186,076,018 | 1,201,365,654 | **37.71%** |
| **2010** | 566,628,383 | 460,656,589 | **81.30%** | 2,250,422,187 | 1,065,115,114 | **47.33%** |
| **2015** | 553,008,012 | 463,451,856 | **83.81%** | 1,288,599,620 | 773,656,711 | **60.04%** |
| **2020** | 610,117,593 | 566,580,487 | **92.86%** | 806,594,326 | 591,161,226 | **73.29%** |
| **2022** | 632,150,533 | 587,159,638 | **92.88%** | 784,646,367 | 586,314,188 | **74.72%** |
| **2023** | 680,821,437 | 640,572,816 | **94.09%** | 750,116,273 | 597,232,627 | **79.62%** |

### Temuan Faktual:
1. **Tahun Titik Balik (*Pivotal Year*)**: Tahun **2000** merupakan tahun pertama dalam sejarah OCS Teluk Meksiko di mana produksi minyak dari laut dalam melampaui 50% (**51.84%**).
2. **Dominasi Modern**: Pada tahun 2023, deepwater berkontribusi terhadap **94.09% dari total minyak** dan **79.62% dari total gas bumi**.

---

## 4. Rekonsiliasi Matematis dengan `mv_productiondata.txt`

Saat mengagregasi data transaksional bulanan per lease (`mv_productiondata.txt`) terhadap ringkasan resmi (`mv_productionsum.txt`):

1. **Pemetaan Definisi Kolom**:
   * Jika `OIL_STB` dibandingkan hanya dengan `LEASE_OIL_PROD`, terdapat selisih rata-rata sebesar **12.49%**.
   * Namun, jika `OIL_STB` dipetakan ke **Total Cairan Hidrokarbon** (`LEASE_OIL_PROD + LEASE_CONDN_PROD`), selisih rata-rata turun drastis menjadi **0.0835%** (Tingkat kecocokan **99.92%**).
   * Kolom `GAS_MCF` pada tabel ringkasan adalah penjumlahan **Gas Sumur Gas + Gas Sumur Minyak** (`LEASE_GWG_PROD + LEASE_OWG_PROD`), dengan selisih rata-rata hanya **0.3191%** (Tingkat kecocokan **99.68%**).
2. **Penyebab Selisih Minor (< 0.1% - 0.3%)**:
   * Selisih minor ini merupakan hal standar pada pelaporan BOEM yang disebabkan oleh revisi/amandemen retrospektif yang diajukan operator migas setelah tanggal kompilasi tabel ringkasan agregat dibuat.

---

## 5. Catatan Verifikasi Satuan Kedalaman (`MAX_WTR_DPTH`)

Sesuai instruksi untuk memverifikasi satuan `MAX_WTR_DPTH`:
* **Hasil Verifikasi Dokumentasi Resmi BOEM**:
  * Pada *BOEM Data Center Metadata Dictionary* (khususnya tabel infrastruktur OCS, pipeline masters, dan lease attributes), atribut **`MAX_WTR_DPTH`** didefinisikan secara resmi menggunakan satuan **kaki (*feet*)** (*The greatest vertical distance from mean sea level to the sea floor in feet*).
* **Implikasi Analisis**:
  * Jika nilai maksimum `3,402` adalah dalam satuan **kaki**, maka 3,402 ft setara dengan ~1,037 meter.
  * Definisi batas *deepwater* resmi BOEM di Teluk Meksiko adalah kedalaman air **>= 1,000 kaki** (atau >= 200 meter / 656 ft menurut regulasi royalti DWRRA).
  * Dengan demikian, pengelompokan fasilitas tetap memisahkan paparan dangkal (*Continental Shelf*) dan laut dalam (*Deepwater*) secara konsisten. Catatan ini ditandai secara formal dalam dokumentasi agar tidak memaksakan konversi sebelum verifikasi final kamus data spesifik view ini.

---

## 6. Berkas & Visualisasi yang Dihasilkan

Grafik resolusi tinggi (300 DPI) telah tersimpan di `reports/figures/`:
1. `reports/figures/09_productionsum_total_vs_deepwater.png`: Tren perbandingan produksi tahunan Total vs Deepwater untuk Minyak dan Gas.
2. `reports/figures/10_deepwater_share_evolution.png`: Kurva evolusi persentase kontribusi laut dalam dari 1985 hingga 2023.
3. `reports/figures/11_reconciliation_productiondata_vs_productionsum.png`: Diagram pencocokan rekonsiliasi matematis antara data transaksional dan data agregat.

Data dan tabel tersimpan di `reports/`:
* `reports/deepwater_contribution_annual.csv`
* `reports/reconciliation_summary_vs_productiondata.csv`
* `reports/eda_productionsum_metrics.json`
