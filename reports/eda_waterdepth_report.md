# Laporan EDA: Dataset Kedalaman Air BOEM (`mv_production_waterdepth.txt`)
**Proyek**: Offshore Supply Logistics Performance Analysis  
**Tahap**: EDA Karakteristik Fasilitas & Kedalaman Air Offshore  
**Tanggal Eksekusi**: 2026-11-29  

---

## 1. Validasi Integritas File & Struktur Dataset

| Parameter | File Original (Root) | File Raw Copy (`data/raw/boem/`) | Status Integritas |
| :--- | :--- | :--- | :--- |
| **Path** | `mv_production_waterdepth.txt` | `data/raw/boem/mv_production_waterdepth.txt` | Valid |
| **Ukuran** | 501,770 bytes (~490.01 KB) | 501,770 bytes (~490.01 KB) | Cocok 100% |
| **MD5 Hash** | `0afba0826072d1482246a0dca104c721` | `0afba0826072d1482246a0dca104c721` | Identik (Byte-for-byte) |
| **Total Baris** | 31,721 baris data | 31,721 baris data | Cocok 100% |
| **Jumlah Kolom**| 2 kolom | 2 kolom | Cocok 100% |

### Kamus Kolom & Tipe Data
1. `LEASE_NUMBER` (Object/String): Nomor identifikasi sewa blok migas OCS (Outer Continental Shelf).
2. `MAX_WTR_DPTH` (Int64): Kedalaman air maksimum blok dalam satuan **kaki (*feet*)** (rentang: 0 s/d 3,402 feet / ~1,037 meter).

---

## 2. Kualitas Data & Validitas Nilai

* **Missing Values**: **0 missing values** (100% data terisi lengkap pada kedua kolom).
* **Duplikasi Baris**:
  * **0 baris duplikat persis**.
  * **0 duplikat pada `LEASE_NUMBER`** (Setiap lease memiliki tepat 1 nilai kedalaman air unik).
* **Validitas Nilai Kedalaman (`MAX_WTR_DPTH`)**:
  * Nilai minimum: **0 feet** (Tepat 1 record berada di garis pantai/shoreline).
  * Nilai maksimum: **3,402 feet** (~1,036.9 meter).
  * Nilai negatif: **0 nilai negatif**.

---

## 3. Analisis Statistik Distribusi Kedalaman Air

| Metrik Statistik | Nilai Asli (Feet) | Nilai Konversi (Meter) |
| :--- | :--- | :--- |
| **Rata-rata (*Mean*)** | 703.48 ft | ~214.42 m |
| **Standar Deviasi** | 860.07 ft | ~262.15 m |
| **Minimum** | 0.00 ft | 0.00 m |
| **Persentil 25% (Q1)** | 33.00 ft | ~10.06 m |
| **Median (50% / Q2)** | 130.00 ft | ~39.62 m |
| **Persentil 75% (Q3)** | 1,327.00 ft | ~404.47 m |
| **Persentil 90%** | 2,100.00 ft | ~640.08 m |
| **Persentil 99%** | 2,976.80 ft | ~907.33 m |
| **Maksimum** | 3,402.00 ft | ~1,036.93 m |

---

## 4. Kategorisasi Kedalaman Air (Kategori Analitis Penelitian)

Kategori berikut ditetapkan untuk kebutuhan analisis dalam penelitian ini dan **bukan merupakan klasifikasi regulasi resmi BOEM**:
1. **Shallow Water (Continental Shelf)**: `< 656 feet` (< 200 m).
2. **Deepwater**: `656 s/d 3,280 feet` (200 m s/d < 1,000 m).
3. **Ultra-Deepwater**: `>= 3,281 feet` (>= 1,000 m).

> [!NOTE]
> *Catatan Metodologis*: Ambang batas 656 ft (≈200 m) dan 3.281 ft (≈1.000 m) dipilih sebagai pendekatan analitik yang transparan. Validasi silang dengan `mv_productionsumwd.txt` menunjukkan bahwa definisi *deepwater* resmi BOEM pada tabel ringkasan mungkin tidak menggunakan satu angka *cutoff* tunggal yang identik.

### Distribusi Seluruh Lease OCS:

| Kategori Kedalaman | Definisi (Feet / Meter) | Jumlah Total Lease OCS | Persentase Total |
| :--- | :--- | :---: | :---: |
| **Shallow Water** | `< 656 ft` (< 200m) | 19,251 lease | 60.69% |
| **Deepwater** | `656–3,280 ft` (200–1000m) | 12,441 lease | 39.22% |
| **Ultra-Deepwater** | `>= 3,281 ft` (>= 1000m) | 29 lease | 0.09% |
| **TOTAL** | | **31,721 lease** | **100.00%** |

---

## 5. Analisis Hubungan & Tingkat Kecocokan dengan `mv_productiondata.txt`

1. **Tingkat Kecocokan (*Match Rate*)**:
   * Total lease unik pada data produksi: **3,983 lease**.
   * Lease yang berhasil dicocokkan (*matched*): **3,954 lease (99.27%)**.
   * Lease produksi yang tidak terhubung (*unmatched*): **29 lease (0.73%)**, seluruhnya berawalan huruf **"S"** (*State Submerged Lands*).
2. **Dampak Volume dari Lease yang Tidak Terhubung**:
   * Minyak: 9,266,486 STB (**hanya 0.039%** dari total produksi historis).
   * **Kesimpulan Faktual**: **99.961% volume minyak historis terhubung** dengan data kedalaman air.
3. **Status Ultra-Deepwater**:
   * Seluruh 29 lease Ultra-Deepwater pada master kedalaman **tidak ditemukan** dalam dataset produksi bulanan.
   * Status produksi kategori Ultra-Deepwater: **Tidak dapat ditentukan (unmatched)**, bukan "0 volume produksi terbukti".
   * Oleh karena itu, tabel agregasi produksi berdasarkan depth tier (`production_by_depth_tier.csv`) hanya memuat kategori Shallow Water dan Deepwater.

---

## 6. Pangsa Produksi Berdasarkan Kategori Kedalaman (Lease yang Cocok)

| Kategori Kedalaman | Jumlah Lease Cocok | Total Minyak Historis (STB) | Pangsa Minyak (%) | Pangsa Gas (%) | Pangsa Air (%) |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **Shallow Water (<656 ft)** | 3,578 | 12,174,802,846 | **51.31%** | **89.02%** | **86.39%** |
| **Deepwater (656–3,280 ft)** | 376 | 11,552,602,099 | **48.69%** | **10.98%** | **13.61%** |

> [!IMPORTANT]
> Tabel di atas hanya mencerminkan produksi dari 3.954 lease yang berhasil dicocokkan. Kategori Ultra-Deepwater tidak tampil karena 29 lease master Ultra-Deepwater tidak ditemukan pada data produksi, sehingga status produksinya tidak dapat ditentukan.

---

## 7. Berkas & Visualisasi yang Dihasilkan

* `scripts/eda_boem_waterdepth.py`
* `reports/eda_waterdepth_metrics.json`
* `reports/production_by_depth_tier.csv`
* `reports/annual_production_by_depth_tier.csv`
* `reports/unmatched_leases_summary.csv`
* `reports/figures/05_water_depth_distribution.png`
* `reports/figures/06_depth_tier_shares_overall_vs_producing.png`
* `reports/figures/07_annual_oil_production_by_depth_tier.png`
* `reports/figures/08_lease_matching_and_oil_share.png`
