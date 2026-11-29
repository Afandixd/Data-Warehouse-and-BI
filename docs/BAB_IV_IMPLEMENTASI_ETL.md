# BAB IV IMPLEMENTASI EXTRACT, TRANSFORM, LOAD (ETL)

## 4.1 Arsitektur dan Lingkungan Teknologi ETL

Implementasi *Extract, Transform, Load* (ETL) dalam proyek perancangan *Data Warehouse* logistik *offshore* ini memegang peranan krusial sebagai jembatan rekayasa data yang mengintegrasikan, membersihkan, dan mentransformasikan data telemetri pergerakan kapal serta data kontekstual produksi migas menjadi struktur data yang siap dianalisis. Pada konteks studi kasus PT Batam Aero Technic yang berfokus pada perspektif *Internal Business Process* dalam kerangka *Balanced Scorecard* (BSC), proses ETL bertindak sebagai fondasi pemrosesan data historis pergerakan armada laut dan aktivitas fasilitas lepas pantai di wilayah perairan Teluk Meksiko (*Gulf of Mexico*).

### 4.1.1 Perangkat Keras dan Perangkat Lunak

Seluruh proses ekstraksi, transformasi, validasi kualitas data, dan pembentukan artefak analitis pada repositori proyek ini diimplementasikan menggunakan arsitektur pemrosesan data berbasis Python. Lingkungan perangkat keras dan perangkat lunak yang secara riil digunakan dalam pengerjaan teknis proyek terdokumentasi sebagai berikut:

1. **Perangkat Keras (*Hardware Environment*):**
   * Unit Komputasi: Apple MacBook Air (arsitektur Apple Silicon M2, prosesor 8-core CPU dan 10-core GPU).
   * Memori Utama (*RAM*): 16 GB *Unified Memory*.
   * Penyimpanan Fisik: Solid State Drive (SSD) berbasis PCIe berkecepatan tinggi, yang dialokasikan untuk pemrosesan file teks dan data spasial berukuran masif (khususnya dataset AIS sebesar 241,34 MB).

2. **Perangkat Lunak dan Lingkungan Eksekusi (*Software Environment*):**
   * Sistem Operasi: macOS.
   * *Integrated Development Environment* (IDE): Visual Studio Code (VS Code).
   * Bahasa Pemrograman: Python versi 3 (dieksekusi dalam lingkungan virtual terisolasi `.venv`).
   * Sistem Kontrol Versi: Git dan repositori GitHub, dengan penerapan *branching strategy* untuk isolasi pengembangan fitur data warehouse.

3. **Dependensi Library dan Utilitas (*Python Dependencies*):**
   Berdasarkan file konfigurasi dependensi kanonik (`requirements.txt`), ekosistem library yang digunakan meliputi:
   * `pandas==3.1.1`: Pustaka utama untuk manipulasi *data frame*, pembacaan file terstruktur, pembersihan data, penggabungan (*join/merge*), serta agregasi data multi-dimensi.
   * `numpy==2.5.5`: Pustaka komputasi numerik berkinerja tinggi untuk evaluasi kondisi logika matematis, manipulasi *array*, dan kalkulasi statistik deskriptif.
   * `python-dateutil==4.0.0` dan `tzdata==2026.6`: Pustaka parsing dan manipulasi atribut penanggalan dan zona waktu (UTC).
   * `matplotlib==3.11.2` dan `seaborn==0.13.2`: Pustaka pembangkit visualisasi data teknis, distribusi statistik, dan visualisasi metrik performa (*dashboard figures*).
   * Modul Standar Python: `hashlib` (komputasi algoritma *cryptographic checksum* MD5), `json` (serialisasi metrik terstruktur), `pathlib`, dan `os` (manajemen navigasi sistem berkas).

### 4.1.2 Alur Pemrosesan Data Pipeline

Arsitektur *pipeline* ETL yang telah diimplementasikan dalam repositori proyek bersifat terdistribusi per sumber data, di mana setiap modul script bertanggung jawab penuh atas ekstraksi, pembersihan, rekonsiliasi matematis, dan pembentukan metrik indikator kinerja. Alur pemrosesan data riil yang berjalan pada sistem disajikan secara sistematis pada Gambar 4.1 berikut.

```mermaid
flowchart TD
    subgraph S1 ["1. Sumber Data Mentah (Raw Layer / Storage)"]
        A1["processed_AIS_dataset.csv\n(1.098.966 rows, 28 cols)"]
        A2["mv_productiondata.txt\n(873.081 rows, 10 cols)"]
        A3["mv_production_waterdepth.txt\n(31.721 rows, 2 cols)"]
        A4["mv_productionsum.txt\n(39 rows, 3 cols)"]
        A5["mv_productionsumwd.txt\n(39 rows, 3 cols)"]
    end

    subgraph S2 ["2. Ekstraksi & Proteksi (Extract Layer)"]
        B1["Verifikasi Integritas MD5 Checksum\n(Chunk 64 KB, Root vs data/raw/)"]
        B2["Pembacaan Selektif & Parsing Teks\n(pandas.read_csv, quotechar)"]
        B3["Proteksi File Izin Baca-Saja\n(chmod 444)"]
    end

    subgraph S3 ["3. Transformasi & Validasi Data (Transform Layer)"]
        C1["Filter Spasial Kluster 2 Teluk Meksiko\n(dest_cluster == 2 -> 434.111 rows)"]
        C2["Standardisasi Moving vs Stopped\n(Speed_Category: Stopped <= 2 kn, Moving > 2 kn)"]
        C3["Evaluasi Batas 72 Jam ETA\n(np.isclose 72.0 h, evaluasi ceiling effect)"]
        C4["Kalkulasi Agregat Gas & Drop Null Lease\n(TOTAL_GAS = GWG + OWG, Drop 19 Nulls)"]
        C5["Kategorisasi Kedalaman Regulasi BOEM\n(Shallow < 656 ft, Deep 656-3280 ft, Ultra >= 3281 ft)"]
        C6["Rekonsiliasi Matematis Bulanan ke Tahunan\n(Uji Keselarasan Cairan & Gas Makro)"]
        C7["Formulasi 6 KPI Logistik Offshore\n(Perhitungan Indikator Kinerja Armada)"]
    end

    subgraph S4 ["4. Pemuatan & Artefak Analitis (Load Layer)"]
        D1["File Ringkasan Analitis CSV\n(ais_clusters, moving_stats, reconciliation)"]
        D2["Metrik Terstruktur JSON\n(eda_ais, eda_eta, eda_production, eda_waterdepth)"]
        D3["Artefak Visualisasi Statistik PNG\n(Distribusi SOG, Tren Produksi, Dashboard KPI)"]
        D4["File-Based Analytical Outputs\n(CSV, JSON, PNG di reports/)"]
    end

    A1 & A2 & A3 & A4 & A5 --> B1 --> B2 --> B3
    B3 --> C1 & C4 & C5 & C6
    C1 --> C2 --> C3 --> C7
    C4 & C5 & C6 & C7 --> D1 & D2 & D3 --> D4
```

*Gambar 4.1 Diagram Alur Pipeline Pemrosesan Data ETL Aktual*

Alur kerja pada Gambar 4.1 menunjukkan bahwa proses dimulai dari lapisan penyimpanan file mentah yang dilindungi oleh mekanisme verifikasi sidik jari digital (*hash checksum*). Selanjutnya, proses transformasi dilakukan di memori pemrosesan (*in-memory processing*) melalui teknik vektorisasi Pandas untuk menyaring anomali, mengonversi satuan ukuran, dan mengelompokkan data berdasarkan karakteristik operasional armada. Hasil pemrosesan kemudian disimpan ke dalam format artefak analitis berbasis berkas (*File-Based Analytical Outputs*) berupa file CSV ringkasan, JSON metrik terstruktur, dan gambar visualisasi PNG pada direktori `reports/`. Perlu ditegaskan bahwa pemetaan data ke rancangan Fact Constellation yang telah disusun pada BAB III bertindak sebagai panduan konseptual untuk pemuatan Data Warehouse pada tahap implementasi lanjutan, bukan proses pemuatan tabel fisik yang telah selesai di basis data.

---

## 4.2 Tahap Ekstraksi Data (Extract)

Tahap ekstraksi merupakan fondasi awal yang memastikan bahwa seluruh data mentah dari berbagai format dan karakteristik berhasil dibaca ke dalam sistem tanpa mengalami kerusakan struktur data, perubahan encoding karakter, maupun distorsi nilai numerik.

### 4.2.1 Verifikasi Integritas File Sumber

Sebelum dilakukan pembacaan data ke dalam memori komputer, sistem menerapkan protokol verifikasi integritas data (*data integrity validation*). Protokol ini dirancang untuk mencegah terjadinya korupsi data akibat transmisi file atau kesalahan modifikasi yang tidak disengaja oleh editor teks. Mekanisme verifikasi diimplementasikan melalui pembuatan fungsi hashing berbasis algoritma MD5 (*Message Digest Algorithm 5*):

```python
def compute_file_hash(filepath):
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            hasher.update(chunk)
    return hasher.hexdigest()
```

Fungsi di atas membaca file secara biner per blok data berukuran 64 KB (65.536 byte). Prosedur ini sangat efisien dari sisi konsumsi memori karena tidak memuat keseluruhan file ke dalam RAM sekaligus. Script kemudian membandingkan nilai hash MD5 antara file kanonik di direktori `data/raw/` dengan salinan kerja di direktori root proyek menggunakan pernyataan asersi teknis:

```python
assert orig_hash == raw_hash, "MD5 mismatch between original and raw copy!"
```

Jika terjadi ketidakcocokan nilai hash (misalnya terdeteksi karakter liar atau baris terpotong), eksekusi program akan secara otomatis dihentikan sebelum data diproses. Sebagai langkah proteksi tambahan, sistem file pada tingkat sistem operasi dikunci dengan izin baca-saja (*read-only* melalui perintah shell `chmod 444`) pada seluruh file data mentah.

### 4.2.2 Ekstraksi Dataset AIS Telemetri Kapal

Dataset pelacakan kapal otomatis (*Automatic Identification System* - AIS) diekstraksi dari file `processed_AIS_dataset.csv`. Dataset ini menyimpan rekaman sinyal transponder kapal di perairan Amerika Serikat selama 24 jam penuh pada tanggal 31 Maret 2022 (rentang waktu: 00:00:00 s/d 23:59:59 UTC). Karakteristik ekstraksi data AIS mencakup:
* **Ukuran File Fisik:** 241.343.614 byte (~230,16 MB).
* **Dimensi Ekstraksi:** Sebanyak **1.098.966 baris** observasi dan **28 atribut** data.
* **Metode Pembacaan:** Pembacaan menggunakan fungsi `pandas.read_csv()`. Pada modul evaluasi khusus distribusi durasi transit (`scripts/eda_ais_eta_distribution.py`), pembacaan dilakukan secara hemat memori (*selective extraction*) dengan mendefinisikan parameter `usecols` untuk hanya memuat kolom `ETA_hours`, `SOG`, dan `dest_cluster`.
* **Peran dalam Analisis:** AIS bertindak sebagai data fakta operasional utama (*primary fact source*) untuk mengukur tingkat pergerakan kapal, kecepatan operasional, durasi estimasi transit, dan konsentrasi jenis kapal di zona logistik Teluk Meksiko.

### 4.2.3 Ekstraksi Dataset Produksi dan Kedalaman BOEM

Data kontekstual lingkungan industri offshore diperoleh dari *Bureau of Ocean Energy Management* (BOEM), sebuah badan pemerintah federal Amerika Serikat yang mengelola sumber daya energi lepas pantai. Terdapat empat dataset terpisah yang diekstraksi menggunakan fungsi `pandas.read_csv()` dengan parameter pembatas teks `quotechar='"'`:

1. **Data Produksi Bulanan per Lease (*Monthly Lease-Level Production Data* - `mv_productiondata.txt`):**
   * Ukuran File: 55.575.857 byte (~53,00 MB).
   * Dimensi: Sebanyak **873.081 baris** data produksi bulanan per lease dan **10 atribut**.
   * Karakteristik Data: Merekam volume produksi bulanan per wilayah kontrak (*lease number*) dari tahun 1947 hingga awal 2026, mencakup produksi minyak mentah (*lease oil*), kondensat (*condensate*), gas sumur gas (*gas-well gas*), gas sumur minyak (*oil-well gas*), dan air terproduksi (*produced water*).

2. **Data Kedalaman Perairan Fasilitas (*Water Depth Data* - `mv_production_waterdepth.txt`):**
   * Ukuran File: 501.770 byte (~490,01 KB).
   * Dimensi: Sebanyak **31.721 baris** unik dan **2 atribut** (`LEASE_NUMBER` dan `MAX_WTR_DPTH`).
   * Karakteristik Data: Menyimpan informasi kedalaman perairan maksimum dalam satuan *feet* untuk setiap wilayah sewa offshore di Teluk Meksiko.

3. **Data Ringkasan Produksi Tahunan Keseluruhan (*Annual Summary Overall* - `mv_productionsum.txt`):**
   * Ukuran File: 1.315 byte.
   * Dimensi: Sebanyak **39 baris** data tahunan (1985–2023) dan **3 atribut** (`PROD_YEAR`, `OIL_STB`, `GAS_MCF`).
   * Karakteristik Data: Rekapitulasi makro volume cairan minyak dan gas untuk seluruh wilayah Teluk Meksiko (*Outer Continental Shelf*).

4. **Data Ringkasan Produksi Tahunan Air Dalam (*Annual Summary Deepwater* - `mv_productionsumwd.txt`):**
   * Ukuran File: 1.270 byte.
   * Dimensi: Sebanyak **39 baris** data tahunan (1985–2023) dan **3 atribut** (`PROD_YEAR`, `OIL_STB`, `GAS_MCF`).
   * Karakteristik Data: Rekapitulasi volume cairan minyak dan gas khusus wilayah perairan dalam (*deepwater*). Data ini merupakan bagian himpunan bagian (*subset*) dari produksi tahunan keseluruhan.

### 4.2.4 Inventaris Data Mentah Hasil Ekstraksi

Hasil inventarisasi teknis terhadap seluruh sumber data mentah yang diekstraksi ke dalam sistem dirangkum pada Tabel 4.1.

*Tabel 4.1 Inventaris Sumber Data Mentah Hasil Ekstraksi*

| No. | Nama File Sumber | Format File | Delimiter / Encoding | Ukuran File (Byte) | Jumlah Record | Jumlah Kolom | Tujuan Penggunaan dalam Analisis |
|:---:|---|:---:|:---:|:---:|---:|---:|---|
| 1 | `processed_AIS_dataset.csv` | CSV | Koma (`,`) / ASCII | 241.343.614 | 1.098.966 | 28 | Sumber utama fakta pergerakan armada kapal (*Fact AIS Movement*) dan dimensi kapal/geografi. |
| 2 | `mv_productiondata.txt` | TXT | Koma (`,`) / ASCII | 55.575.857 | 873.081 | 10 | Sumber data fakta produksi bulanan per wilayah kontrak (*Fact Production Monthly*). |
| 3 | `mv_production_waterdepth.txt` | TXT | Koma (`,`) / ASCII | 501.770 | 31.721 | 2 | Dimensi pengayaan karakteristik kedalaman wilayah perairan (*Dim Water Depth / Dim Lease*). |
| 4 | `mv_productionsum.txt` | TXT | Koma (`,`) / ASCII | 1.315 | 39 | 3 | Sumber fakta rekapitulasi tahunan keseluruhan (*Fact Production Annual - Overall*). |
| 5 | `mv_productionsumwd.txt` | TXT | Koma (`,`) / ASCII | 1.270 | 39 | 3 | Sumber fakta rekapitulasi tahunan perairan dalam (*Fact Production Annual - Deepwater*). |

---

## 4.3 Tahap Transformasi Data (Transform)

Tahap transformasi data merupakan inti dari pemrosesan logika bisnis dalam proyek ini. Pada tahap ini, data yang telah diekstraksi dibersihkan dari nilai anomali, disaring berdasarkan batas geografis penelitian, distandardisasi menurut aturan kinematika maritim, direkonsiliasi antar-sumber data, dan dihitung untuk menghasilkan indikator kinerja utama logistik *offshore*.

### 4.3.1 Pembersihan dan Filter Spasial Kluster 2 Teluk Meksiko (AIS)

Dataset AIS mentah berskala nasional mencakup data pergerakan kapal di delapan kluster pelabuhan dan perairan utama Amerika Serikat (berdasarkan atribut `dest_cluster` bernilai 0 hingga 7). Mengingat ruang lingkup penelitian berfokus pada aktivitas logistik lepas pantai industri migas Teluk Meksiko (*Gulf of Mexico*), dilakukan pemfilteran baris secara spasial:

```python
c2 = df[df['dest_cluster'] == 2].copy()
```

Pemilihan Kluster 2 didasarkan pada karakteristik koordinat geografisnya:
* Titik Pusat Kluster Tujuan (*Destination Center*): Terletak pada koordinat lintang `dest_lat = 29,4809` LU dan bujur `dest_lon = -92,2121` BB, yang berlokasi di perairan pesisir selatan Negara Bagian Louisiana. Area ini merupakan koridor maritim tersibuk di Amerika Serikat yang melayani pangkalan suplai logistik *offshore* (seperti Port Fourchon dan Morgan City) menuju ribuan platform migas di Teluk Meksiko.
* Hasil Pemfilteran: Dari total 1.098.966 record nasional, Kluster 2 menyaring sebanyak **434.111 record (39,50% dari keseluruhan dataset)**.
* Armada Kapal Terlibat: Kluster 2 mencakup aktivitas dari **3.513 kapal unik** (berdasarkan nomor identitas transponder maritim / `MMSI`).

### 4.3.2 Standardisasi Definisi Kinematika Moving vs Stopped

Klasifikasi pergerakan pada implementasi final menggunakan atribut `Speed_Category` secara eksplisit. Observasi Moving hanya mencakup kategori `Slow`, `Moderate`, dan `Fast`, sedangkan kategori Stopped hanya mencakup `Stopped`. Kategori kosong atau kategori lain tidak otomatis dimasukkan ke kelompok Moving. Dengan definisi tersebut, hasil Cluster 2 terdiri atas **96.926 observasi Moving (22,33%)** dan **337.185 observasi Stopped (77,67%)**, sehingga totalnya tepat **434.111 observasi (100,00%)**. Nilai KPI 1 sebesar 24,10% yang muncul pada draf terdahulu tidak digunakan karena tidak konsisten dengan klasifikasi eksplisit yang diterapkan pada script final.

Kategori kecepatan distandardisasikan menjadi empat kelas operasional sebagaimana tercantum pada Tabel 4.2. Moving dihitung secara eksplisit hanya dari `Slow`, `Moderate`, dan `Fast`; Stopped hanya dari `Stopped`. Nilai kosong atau kategori lain tidak otomatis dimasukkan ke Moving.

*Tabel 4.2 Standardisasi Kategori Kecepatan Kapal pada Kluster 2 Teluk Meksiko*

| Kategori Kecepatan (`Speed_Category`) | Rentang Kecepatan (`SOG`) | Klasifikasi Operasional | Jumlah Observasi (Ping) | Persentase terhadap Kluster 2 (%) |
|---|:---:|:---:|---:|---:|
| **Stopped** | 0,0 s/d 2,0 knot | Kapal Berhenti / Tertambat | 337.185 | **77,67%** |
| **Slow** | 2,1 s/d 6,0 knot | Kapal Bergerak Lambat (*Maneuvering*) | 47.050 | 10,84% |
| **Moderate** | 6,1 s/d 12,0 knot | Kapal Bergerak Normal (*Cruising*) | 39.727 | 9,15% |
| **Fast** | > 12,0 knot | Kapal Bergerak Cepat (*Transit Speed*) | 10.149 | 2,34% |
| **TOTAL** | | | **434.111** | **100,00%** |

Melalui standardisasi ini, proporsi kapal bergerak (*Moving*) adalah akumulasi dari kategori Slow, Moderate, dan Fast yaitu sebanyak **96.926 ping (22,33%)**, sedangkan kapal berhenti (*Stopped*) adalah **337.185 ping (77,67%)**. Penjumlahan keduanya menghasilkan tepat **100,00%**, sehingga integritas data untuk KPI 1 dan KPI 3 tervalidasi secara absolut.

### 4.3.3 Penanganan Fenomena Batas Atas ETA 72 Jam

Atribut `ETA_hours` merepresentasikan estimasi waktu kedatangan kapal menuju titik referensi kluster tujuan. Transformasi dan audit khusus yang dijalankan melalui script `scripts/eda_ais_eta_distribution.py` mengungkap adanya fenomena pembatasan nilai (*ceiling effect* / *capped value*):
* Evaluasi kondisi logika numerik dilakukan menggunakan modul NumPy:
  ```python
  capped = np.isclose(eta, 72.0)
  uncapped = eta[~capped]
  ```
* **Proporsi Data yang Terkena Batas:** Sebanyak **72,51%** dari seluruh dataset nasional (796.842 record) dan **75,37%** dari record di Kluster 2 (327.210 record) bernilai tepat **72,00 jam (atau 4.320 menit)**.
* **Karakteristik Pembatasan:** Pembatasan nilai ini terjadi pada **96,58%** observasi kategori Stopped, sedangkan pada kelompok Moving hanya **1,61%** (1.563 dari 96.926 observasi). Temuan ini menunjukkan bahwa nilai ETA pada dataset memiliki efek batas atas 72 jam. Distribusi tersebut tidak cukup untuk memastikan mekanisme internal atau alasan teknis penetapan batas oleh sistem sumber.
* **Dampak terhadap Nilai Tengah (*Median*):**
  * Jika seluruh observasi Kluster 2 dihitung, median berada pada batas **72,00 jam**; 75,37% observasi mencapai nilai batas tersebut.
  * Jika nilai batas 72 jam dikeluarkan secara sepihak, nilai median turun drastis menjadi **20,22 jam**, namun pendekatan ini menimbulkan bias pemangkasan (*truncation bias*).
  * Pada kelompok Moving Kluster 2, median ETA adalah **18,788043 jam (18,79 jam)** apabila nilai 72 jam disertakan. Jika observasi tepat 72 jam dikeluarkan, mediannya menjadi **18,524963 jam (18,52 jam)**. KPI 4 menggunakan median pertama sesuai populasi Moving yang didefinisikan.

Penegasan metodologis yang harus dicatat adalah bahwa nilai `ETA_hours` merupakan hasil estimasi kinematik turunan dari instrumen telemetri kapal, dan tidak merepresentasikan waktu pemenuhan kontrak pengiriman (*on-time delivery*) logistik yang sebenarnya.

### 4.3.4 Transformasi Agregasi Gas dan Penanganan Missing Value Lease (BOEM)

Pada dataset produksi bulanan BOEM (`mv_productiondata.txt`), dilakukan dua transformasi data utama:
1. **Penyatuan Komponen Produksi Gas Alam:**  
   Dataset sumber mencatat produksi gas secara terpisah berdasarkan jenis reservoirnya, yaitu *Gas-Well Gas* (`LEASE_GWG_PROD` - gas non-asosiasi yang diproduksi dari sumur gas) dan *Oil-Well Gas* (`LEASE_OWG_PROD` - gas asosiasi yang diproduksi bersamaan dengan minyak mentah dari sumur minyak). Untuk keperluan pemodelan data warehouse, dilakukan transformasi penambahan atribut komputasi total gas:
   $$\text{TOTAL\_GAS\_PROD} = \text{LEASE\_GWG\_PROD} + \text{LEASE\_OWG\_PROD}$$
   Transformasi ini diimplementasikan pada kode:
   ```python
   df['TOTAL_GAS_PROD'] = df['LEASE_GWG_PROD'] + df['LEASE_OWG_PROD']
   ```
2. **Pembersihan Nilai Kosong (*Missing Value*) pada Identitas Lease:**  
   Pemeriksaan kualitas data mendeteksi adanya **19 record** yang tidak memiliki identitas nomor sewa wilayah (`LEASE_NUMBER` bernilai NaN). Karena `LEASE_NUMBER` merupakan komponen utama *business key* untuk pembentukan tabel dimensi dan tabel fakta produksi bulanan, 19 baris data cacat tersebut dieliminasi dari dataset:
   ```python
   prod_clean = prod.dropna(subset=['LEASE_NUMBER']).copy()
   ```
   Setelah pembersihan, jumlah baris produksi bulanan valid yang siap diproses berkurang dari 873.081 menjadi **873.062 baris**.

### 4.3.5 Kategorisasi Kedalaman Air

Dataset kedalaman perairan BOEM (`mv_production_waterdepth.txt`) menyediakan atribut `MAX_WTR_DPTH` dalam satuan *feet*. Untuk mendukung analisis berdasarkan karakteristik kedalaman perairan, penelitian ini mengelompokkan nilai tersebut menjadi tiga kategori analitis, yaitu Shallow Water, Deepwater, dan Ultra-Deepwater.

Batas kategori ditetapkan untuk kebutuhan analisis dalam penelitian ini, bukan sebagai klaim bahwa ketiganya merupakan klasifikasi regulasi resmi BOEM. Fungsi `get_depth_tier_research_ft()` pada script `scripts/eda_boem_waterdepth.py` digunakan untuk melakukan pemetaan nilai kedalaman menjadi atribut kategorikal `DEPTH_TIER` dengan ketentuan berikut:

```python
def get_depth_tier_research_ft(ft):
    if pd.isna(ft) or ft < 0:
        return 'Unknown / Missing Depth'
    elif ft < 656:
        return 'Shallow Water (<656 ft / <200m)'
    elif ft < 3281:
        return 'Deepwater (656-3280 ft / 200-1000m)'
    else:
        return 'Ultra-Deepwater (>=3281 ft / >=1000m)'
```

Hasil transformasi terhadap 31.721 record master kedalaman ditampilkan pada Tabel 4.3.

*Tabel 4.3 Distribusi Kategori Kedalaman Air*

| Kategori Kedalaman (`DEPTH_TIER`) | Batas Kedalaman (*Feet*) | Ekuivalensi Metrik (*Meter*) | Jumlah Lease | Persentase (%) |
|---|:---:|:---:|---:|---:|
| **Shallow Water** | < 656 | < 200 m | 19.251 | 60,69% |
| **Deepwater** | 656 hingga < 3.281 | 200 hingga < 1.000 m | 12.441 | 39,22% |
| **Ultra-Deepwater** | >= 3.281 | >= 1.000 m | 29 | 0,09% |
| **TOTAL** | | | **31.721** | **100,00%** |

Nilai kedalaman maksimum pada master data adalah 3.402 feet. Selanjutnya, data kedalaman digabungkan dengan data produksi bulanan menggunakan `LEASE_NUMBER` sebagai kunci pencocokan. Dari 3.983 lease unik pada data produksi, sebanyak 3.954 lease berhasil dicocokkan dengan master kedalaman, sedangkan 29 lease tidak memiliki pasangan. Lease yang berhasil dicocokkan mencakup 99,961% volume minyak dan 99,776% volume gas berdasarkan data produksi yang digunakan.

Hasil agregasi produksi berdasarkan kategori kedalaman hanya menampilkan Shallow Water dan Deepwater. Hal ini tidak berarti produksi Ultra-Deepwater bernilai nol. Pemeriksaan pencocokan menunjukkan bahwa 29 record Ultra-Deepwater pada master kedalaman tidak memiliki pasangan pada data produksi, sehingga kontribusi produksinya tidak dapat dihitung melalui integrasi dataset ini. Oleh karena itu, hasil analisis berdasarkan kategori kedalaman perlu dibaca dengan mempertimbangkan keterbatasan pencocokan tersebut.

### 4.3.6 Rekonsiliasi Matematis Produksi Bulanan terhadap Ringkasan Tahunan

Tantangan umum dalam rekayasa data warehouse adalah memastikan bahwa data produksi bulanan per lease (*monthly lease-level production data*) konsisten secara matematis dengan data agregat makro (tahunan). Pada dataset BOEM, terdapat potensi kerancuan terminologi: file tahunan menggunakan nama kolom `OIL_STB` (*Stock Tank Barrels*), sedangkan file bulanan menggunakan kolom `LEASE_OIL_PROD` dan `LEASE_CONDN_PROD`.

Melalui script `scripts/eda_boem_productionsum.py`, dilakukan proses rekonsiliasi matematis dengan mengagregasi data bulanan ke tingkat tahunan (rentang tahun 1985–2023), lalu menggabungkannya (*merge*) dengan dataset ringkasan tahunan `mv_productionsum.txt`:

```python
pdata_ann = pdata.groupby('PROD_YEAR').agg({
    'LEASE_OIL_PROD': 'sum',
    'LEASE_CONDN_PROD': 'sum',
    'LEASE_GWG_PROD': 'sum',
    'LEASE_OWG_PROD': 'sum'
}).reset_index()

pdata_ann['TOTAL_LIQUIDS'] = pdata_ann['LEASE_OIL_PROD'] + pdata_ann['LEASE_CONDN_PROD']
pdata_ann['TOTAL_GAS'] = pdata_ann['LEASE_GWG_PROD'] + pdata_ann['LEASE_OWG_PROD']

recon = psum.merge(pdata_ann, on='PROD_YEAR', how='inner')
recon['LIQUIDS_DIFF_PCT'] = ((recon['TOTAL_LIQUIDS'] - recon['OIL_STB']) / recon['OIL_STB']) * 100
recon['GAS_DIFF_PCT'] = ((recon['TOTAL_GAS'] - recon['GAS_MCF']) / recon['GAS_MCF']) * 100
```

Hasil pengujian rekonsiliasi membuktikan keselarasan definisi data yang sangat kuat:
* Jika `OIL_STB` hanya dibandingkan dengan minyak mentah (`LEASE_OIL_PROD`), terdapat rata-rata selisih absolut sebesar **12,49%**.
* Namun, ketika `OIL_STB` dibandingkan dengan total cairan hidrokarbon (`LEASE_OIL_PROD + LEASE_CONDN_PROD`), rata-rata selisih absolut turun drastis menjadi hanya **0,0835%**. Hal ini membuktikan bahwa metrik `OIL_STB` pada data tahunan mencakup minyak mentah sekaligus kondensat sewa.
* Untuk komponen gas alam, perbandingan antara `GAS_MCF` dengan `TOTAL_GAS` (`LEASE_GWG_PROD + LEASE_OWG_PROD`) menunjukkan rata-rata selisih absolut yang sangat kecil, yaitu **0,3191%**.

Rekonsiliasi ini mengonfirmasi bahwa agregat bulanan dan tahunan BOEM memiliki kedekatan matematis yang tinggi pada periode yang beririsan, dengan selisih yang tetap ada dan membuktikan bahwa data tahunan tidak boleh dijumlahkan ulang dengan data bulanan karena keduanya memiliki *grain* yang berbeda.

### 4.3.6.1 Catatan Cakupan Periode dan Rekonsiliasi

Data produksi bulanan mencakup periode **1947–2026**, sedangkan ringkasan tahunan overall dan deepwater masing-masing mencakup **1985–2023**. Oleh karena itu, rekonsiliasi hanya dilakukan pada periode yang beririsan, yaitu 1985–2023; hasilnya tidak dapat digunakan untuk menyimpulkan kesesuaian di luar periode tersebut. Selisih rata-rata absolut sebesar 12,49% muncul ketika `OIL_STB` dibandingkan hanya dengan `LEASE_OIL_PROD`. Perbandingan yang memasukkan kondensat (`LEASE_OIL_PROD + LEASE_CONDN_PROD`) menghasilkan selisih 0,0835%. Untuk gas, pembanding yang digunakan adalah `LEASE_GWG_PROD + LEASE_OWG_PROD`, dengan selisih 0,3191%. Angka-angka tersebut menunjukkan kedekatan rekonsiliasi, bukan identitas nilai secara persis.

### 4.3.6.2 Dampak Baris Produksi Tanpa LEASE_NUMBER

Sebanyak **19 baris** produksi bulanan memiliki `LEASE_NUMBER` kosong dan dikeluarkan dari dataset bersih karena tidak dapat dipasangkan secara andal dengan identitas lease. Berdasarkan log eksekusi, baris tersebut mengandung **1.759.624 STB** pada `LEASE_OIL_PROD`, **1.932.628 MCF** total gas yang dihitung sebagai `LEASE_GWG_PROD + LEASE_OWG_PROD`, serta **37.098 BBL** air. Total liquids pada baris tersebut juga tercatat **1.759.624 STB**, sama dengan komponen oil; berdasarkan hasil agregat ini tidak ditemukan kontribusi kondensat tambahan pada 19 baris tersebut. Label gas pada dokumentasi merujuk pada total GWG dan OWG, bukan OWG saja. Dampak pengeluaran baris ini perlu dipahami sebagai kehilangan cakupan data beridentitas lease, bukan bukti bahwa volumenya tidak terjadi.

### 4.3.6.3 Interpretasi Agregasi Berdasarkan Kedalaman Air

Master water depth memuat **31.721 lease**: 19.251 Shallow (60,69%), 12.441 Deepwater (39,22%), dan 29 Ultra-deepwater (0,0914%). Dari 3.983 lease produksi, 3.954 cocok dengan master tersebut; cakupan volumenya adalah 99,961% untuk minyak dan 99,776% untuk gas. Namun, `production_by_depth_tier.csv` hanya menampilkan Shallow dan Deepwater. Dengan demikian, output agregasi yang tersedia tidak menunjukkan adanya baris produksi yang teralokasi ke kategori Ultra-deepwater. Ketiadaan kategori pada tabel agregat tidak boleh disamakan dengan ketiadaan lease Ultra-deepwater pada master; 29 lease Ultra-deepwater tetap tercatat di master. Penyebab rinci tidak dapat dipastikan hanya dari ringkasan CSV ini dan perlu ditelusuri pada daftar lease hasil pencocokan beserta volume produksinya.

### 4.3.6.4 Duplikasi AIS dan Grain Observasi

Pemeriksaan AIS menemukan **29 exact duplicate rows** serta **78 duplicate pairs berdasarkan kombinasi `(MMSI, BaseDateTime)`** sesuai hasil audit yang dicatat. Pemeriksaan tersebut merupakan identifikasi kualitas data; script yang disertakan tidak membuktikan bahwa duplikasi tersebut telah dihapus dari dataset sumber atau seluruh output. Oleh sebab itu, hasil analisis tetap harus dibaca dengan catatan bahwa grain Fact AIS Movement adalah satu observasi kapal pada satu timestamp, sementara penanganan deduplikasi masih merupakan pekerjaan lanjutan.

### 4.3.7 Perumusan Enam KPI Logistik Offshore Berbasis Data

Sesuai dengan arahan dokumen resmi `AGENTS.md` dan rancangan skema *Data Warehouse* pada BAB III, enam indikator kinerja utama (*Key Performance Indicators* - KPI) logistik *offshore* diformulasikan secara presisi menggunakan data telemetri AIS Kluster 2 yang telah melalui proses transformasi. Seluruh perhitungan diimplementasikan pada `scripts/eda_ais_dataset.py` baris 142–149.

#### 1. KPI 1: Fleet Movement Activity Rate
* **Tujuan Pengukuran:** Mengukur tingkat keaktifan pergerakan dinamis armada kapal di wilayah perairan Teluk Meksiko.
* **Atribut yang Digunakan:** `Speed_Category` dan `dest_cluster`.
* **Rumus Perhitungan:**
  $$\text{KPI 1} = \frac{\text{Jumlah Ping Bergerak (Non-Stopped)}}{\text{Total Ping Kluster 2}} \times 100\%$$
* **Implementasi Kode:**
  ```python
  KPI_1 = (len(c2[c2['Speed_Category'].isin(['Slow', 'Moderate', 'Fast'])]) / len(c2)) * 100
  ```
* **Hasil Perhitungan:** **22,33%** (96.926 observasi bergerak dari total 434.111 observasi).
* **Interpretasi & Batasan:** Nilai ini menunjukkan bahwa pada hari observasi, mayoritas aktivitas armada di Teluk Meksiko berada dalam kondisi diam atau tertambat, dan hanya sekitar 22% armada yang aktif melakukan manuver atau pelayaran.

#### 2. KPI 2: Average Vessel Operating Speed
* **Tujuan Pengukuran:** Mengukur kecepatan operasional rata-rata pada subset observasi kapal bergerak (*Moving*) dengan `VesselType == 31.0` di Kluster 2.
* **Atribut yang Digunakan:** `SOG` (knots), `VesselType`, dan `Speed_Category`.
* **Rumus Perhitungan:**
  $$\text{KPI 2} = \frac{1}{N_{v31\_moving}} \sum_{i=1}^{N_{v31\_moving}} \text{SOG}_i$$
* **Implementasi Kode:**
  ```python
  v31_c2_moving = c2[(c2['VesselType'] == 31.0) & (c2['Speed_Category'].isin(['Slow', 'Moderate', 'Fast']))]
  KPI_2 = v31_c2_moving['SOG'].mean()
  ```
* **Hasil Perhitungan:** **5,70 knots**.
* **Interpretasi & Batasan:** Sesuai implementasi kode aktual, KPI ini **dihitung secara spesifik dari subset observasi pergerakan kapal berstatus bergerak (`Moving`) dengan kode numerik `VesselType == 31.0` di Kluster 2**, bukan dari seluruh observasi kapal bergerak. Dalam dataset AIS, atribut `VesselType` merupakan klasifikasi numerik mentah dari transponder kapal. Mengacu pada standar teknis maritim ITU (*ITU-R Recommendation M.1371*), kode 31 dialokasikan untuk kategori kapal penunda (*Towing*). Namun, dataset AIS tidak memuat manifes kargo operasional atau konfirmasi fungsi tugas kapal di lapangan. Oleh karena itu, analisis ini tidak menyimpulkan atau mengasumsikan bahwa seluruh observasi dengan `VesselType 31.0` secara otomatis merupakan *Offshore Supply Vessel* (OSV) atau *Platform Supply Vessel* (PSV). Nilai 5,70 knot murni merepresentasikan rata-rata kecepatan observasi bergerak (*SOG*) untuk kapal dengan kode `VesselType 31.0` di wilayah Kluster 2.

#### 3. KPI 3: Fleet Stopped Activity Ratio
* **Tujuan Pengukuran:** Mengukur proporsi observasi AIS yang masuk kategori kecepatan `Stopped` sesuai klasifikasi pada dataset.
* **Atribut yang Digunakan:** `Speed_Category` dan `dest_cluster`.
* **Rumus Perhitungan:**
  $$\text{KPI 3} = \frac{\text{Jumlah Ping Berhenti (Stopped)}}{\text{Total Ping Kluster 2}} \times 100\%$$
* **Implementasi Kode:**
  ```python
  KPI_3 = ((c2['Speed_Category'] == 'Stopped').sum() / len(c2)) * 100
  ```
* **Hasil Perhitungan:** **77,67%** (337.185 observasi berhenti dari total 434.111 observasi).
* **Interpretasi & Batasan:** Tingginya rasio observasi Stopped menunjukkan bahwa sebagian besar rekaman pada Cluster 2 berada dalam kategori kecepatan berhenti. Data AIS yang digunakan tidak cukup untuk menentukan apakah kondisi tersebut berkaitan dengan bongkar muat, berlabuh, menunggu instruksi, atau aktivitas operasional tertentu lainnya.

#### 4. KPI 4: Estimated Transit Duration
* **Tujuan Pengukuran:** Merangkum median atribut ETA pada observasi kategori Moving di Cluster 2.
* **Atribut yang Digunakan:** `ETA_hours` dan `Speed_Category`.
* **Rumus Perhitungan:**
  $$\text{KPI 4} = \text{Median}\left(\text{ETA\_hours}_{\text{Moving}}\right)$$
* **Implementasi Kode:**
  ```python
  KPI_4 = c2[c2['Speed_Category'].isin(['Slow', 'Moderate', 'Fast'])]['ETA_hours'].median()
  ```
* **Hasil Perhitungan:** **18,79 jam**.
* **Interpretasi & Batasan:** Metrik ini merepresentasikan nilai median estimasi waktu perjalanan bagi kapal-kapal yang sedang bergerak aktif di Kluster 2. Angka ini wajib dilaporkan bersamaan dengan temuan *ceiling effect* (di mana hanya 1,61% observasi Moving Cluster 2 mencapai batas 72 jam). Nilai 18,79 jam tidak boleh diklaim sebagai durasi siklus distribusi barang yang terverifikasi secara kontraktual.

#### 5. KPI 5: Average Destination Distance
* **Tujuan Pengukuran:** Mengukur rata-rata jarak geometris garis lurus (*straight-line distance*) antara posisi observasi kapal dengan titik pusat koordinat kluster tujuan (*cluster center*).
* **Atribut yang Digunakan:** `dist_km` dan `dest_cluster`.
* **Rumus Perhitungan:**
  $$\text{KPI 5} = \frac{1}{N_{c2}} \sum_{i=1}^{N_{c2}} \text{dist\_km}_i$$
* **Implementasi Kode:**
  ```python
  KPI_5 = c2['dist_km'].mean()
  ```
* **Hasil Perhitungan:** **249,68 km**.
* **Interpretasi & Batasan:** Atribut `dist_km` pada dataset dihitung berdasarkan formula jarak garis lurus (*straight-line distance / Great Circle distance*) dari titik koordinat kapal (`LAT`, `LON`) menuju titik pusat koordinat kluster tujuan (`dest_lat = 29,4809`, `dest_lon = -92,2121`). Nilai ini **bukan jarak tempuh aktual kapal (*actual distance traveled*)**, dan tidak merepresentasikan jarak fisik riil menuju pelabuhan tertentu, dermaga pangkalan, maupun fasilitas anjungan lepas pantai spesifik, karena titik referensi tersebut murni titik pusat matematis Kluster 2 (*cluster center*). Perhitungan ini juga tidak memperhitungkan alur navigasi pelayaran (*shipping channels*), batas kedalaman perairan, maupun kondisi hidrografi riil. *(Catatan: Nama KPI resmi adalah Average Destination Distance; nilai `dist_km` tetap merepresentasikan jarak koordinat kapal ke pusat matematis Cluster 2, bukan jarak perjalanan atau jarak ke fasilitas tertentu).*

#### 6. KPI 6: Offshore Logistics Fleet Concentration
* **Tujuan Pengukuran:** Mengukur proporsi observasi AIS dengan kode numerik `VesselType == 31.0` terhadap seluruh observasi AIS di wilayah Kluster 2.
* **Atribut yang Digunakan:** `VesselType` dan `dest_cluster`.
* **Rumus Perhitungan:**
  $$\text{KPI 6} = \frac{\text{Jumlah Observasi AIS dengan VesselType 31.0 di Kluster 2}}{\text{Total Observasi AIS di Kluster 2}} \times 100\%$$
* **Implementasi Kode:**
  ```python
  KPI_6 = (len(c2[c2['VesselType'] == 31.0]) / len(c2)) * 100
  ```
* **Hasil Perhitungan:** **55,11%** (239.257 observasi kapal Tipe 31 dari total 434.111 observasi).
* **Interpretasi & Batasan:** Angka 55,11% menunjukkan proporsi observasi AIS dengan `VesselType == 31.0` (239.257 ping) terhadap seluruh observasi AIS pada Kluster 2 (434.111 ping). Angka ini menunjukkan konsentrasi frekuensi transmisi data telemetri dari kapal berkode `VesselType 31.0` di wilayah Teluk Meksiko, **bukan persentase jumlah armada kapal fisik aktual secara individual dan bukan konsentrasi kapal OSV/PSV secara definitif**. Peningkatan proporsi dari 36,43% pada skala nasional menjadi 55,11% pada Kluster 2 mengindikasikan tingginya frekuensi rekaman sinyal kapal dengan kategori kode tersebut di perairan pesisir selatan Louisiana dibandingkan wilayah perairan lainnya. *(Catatan: Di dalam kode script lama, metrik ini dinamai `Offshore_Fleet_Intensity_Pct`, namun nama resmi yang ditetapkan untuk laporan akademik adalah Offshore Logistics Fleet Concentration).*

Ringkasan formulasi matematis dan hasil perhitungan keenam KPI logistik *offshore* disajikan pada Tabel 4.4.

*Tabel 4.4 Rangkuman Formulasi dan Capaian Enam KPI Logistik Offshore (Kluster 2 Teluk Meksiko)*

| No. | Nama Resmi KPI | Atribut Sumber | Formula Matematis Berbasis Data | Capaian Aktual | Makna Operasional Logistik |
|:---:|---|---|---|:---:|---|
| **1** | **Fleet Movement Activity Rate** | `Speed_Category` | $\frac{\sum \text{Ping (Non-Stopped)}}{\sum \text{Ping Kluster 2}} \times 100\%$ | **22,33%** | Proporsi armada laut yang aktif berlayar/bergerak (96.926 ping). |
| **2** | **Average Vessel Operating Speed** | `SOG`, `VesselType` | $\text{Mean}(\text{SOG})$ observasi Moving dengan VesselType 31.0 | **5,70 knots** | Kecepatan rata-rata subset observasi bergerak dengan kode VesselType 31.0 di Kluster 2. |
| **3** | **Fleet Stopped Activity Ratio** | `Speed_Category` | $\frac{\sum \text{Ping (Stopped)}}{\sum \text{Ping Kluster 2}} \times 100\%$ | **77,67%** | Proporsi observasi kategori Stopped sebesar 77,67% (337.185 observasi); aktivitas spesifik tidak dapat dipastikan dari status ini. |
| **4** | **Estimated Transit Duration** | `ETA_hours` | $\text{Median}(\text{ETA\_hours})$ observasi kategori Moving | **18,79 jam** | Median atribut ETA observasi Moving Cluster 2; bukan durasi perjalanan aktual yang terverifikasi. |
| **5** | **Average Destination Distance** | `dist_km` | $\text{Mean}(\text{dist\_km})$ seluruh ping Kluster 2 | **249,68 km** | Rata-rata jarak garis lurus posisi observasi kapal terhadap titik pusat koordinat Kluster 2. |
| **6** | **Offshore Logistics Fleet Concentration** | `VesselType` | $\frac{\sum \text{Ping VesselType 31.0}}{\sum \text{Ping Kluster 2}} \times 100\%$ | **55,11%** | Proporsi observasi AIS dengan kode VesselType 31.0 terhadap seluruh observasi di Kluster 2. |

---

## 4.4 Tahap Pemuatan Data (Load) dan Validasi

### 4.4.1 Strategi Pemetaan ke Rancangan Data Warehouse

Berdasarkan rancangan skema *Data Warehouse* berbasis model konstelasi fakta (*Fact Constellation Schema*) yang dirancang pada BAB III, data hasil transformasi dipersiapkan untuk dipetakan ke dalam tabel fakta dan tabel dimensi. Strategi pemetaan konseptual tersebut dirinci sebagai berikut:

1. **Pemetaan ke Tabel Fakta (*Fact Tables*):**
   * `Fact_AIS_Movement`: Dirancang dengan grain satu observasi kapal pada satu timestamp dan cakupan analisis Kluster 2 (434.111 observasi). Measures yang direncanakan mencakup `SOG`, `COG`, `dist_km`, `ETA_hours`, flag indikator `is_moving`, `is_stopped`, serta foreign key menuju tabel dimensi terkait.
   * `Fact_Production_Monthly`: Dirancang untuk menampung 873.062 record produksi bulanan setelah 19 baris tanpa LEASE_NUMBER dikeluarkan. Measures mencakup `LEASE_OIL_PROD`, `LEASE_CONDN_PROD`, `LEASE_GWG_PROD`, `LEASE_OWG_PROD`, `TOTAL_GAS_PROD`, `LEASE_WTR_PROD`, dan `LEASE_PROD_COMP`.
   * `Fact_Production_Annual`: Dirancang untuk menampung 78 record (39 tahun $\times$ 2 cakupan: Overall dan Deepwater). Measures mencakup `OIL_STB` dan `GAS_MCF`.

2. **Pemetaan ke Tabel Dimensi (*Dimension Tables*):**
   * `Dim_Vessel`: Direncanakan dibentuk dari atribut kapal unik pada AIS (`MMSI`, `VesselName`, `IMO`, `CallSign`, `VesselType`, `Length`, `Width`, `Draft`).
   * `Dim_Date` dan `Dim_Time`: Direncanakan dibentuk dari ekstraksi atribut penanggalan `BaseDateTime` pada AIS serta kombinasi `PROD_YEAR` dan `PROD_MONTH` pada BOEM.
   * `Dim_Cluster` / `Dim_Geography`: Direncanakan dibentuk dari atribut kluster spasial (`dest_cluster`, `dest_lat`, `dest_lon`).
   * `Dim_Lease`: Direncanakan dibentuk dari data wilayah sewa BOEM (`LEASE_NUMBER`, `MAX_WTR_DPTH`, `DEPTH_TIER`).
   * `Dim_Production_Scope`: Dimensi statis untuk membedakan cakupan produksi makro (`Scope_ID = 1` untuk *Overall*, `Scope_ID = 2` untuk *Deepwater*).

*Pernyataan Keterbatasan Implementasi:*  
Harus ditegaskan secara transparan bahwa pemetaan di atas saat ini **berada pada tingkat rancangan konseptual dan struktural pemrosesan memori**. Pemuatan fisik ke basis data relasional menggunakan perintah DDL SQL (`CREATE TABLE`), pembuatan kunci tiruan (*surrogate key*), pembuatan indeks, dan penegakan kunci asing (*foreign key constraints*) ke dalam basis data fisik `dw_offshore_logistics` **belum diimplementasikan dalam siklus sprint teknis saat ini**.

### 4.4.2 Status Pemuatan Hasil Transformasi

Sebagai wujud implementasi tahap *Load* yang dapat diverifikasi secara aktual di repositori, seluruh hasil transformasi dan agregasi data dimuat dan disimpan ke dalam media penyimpanan berkas terstruktur (*file-based analytical storage*) pada folder `reports/`. Berkas-berkas artefak hasil pemrosesan tersebut meliputi:

1. **File Ringkasan Analitis Berformat CSV:**
   * `reports/ais_clusters_summary.csv`: Ringkasan profil spasial 8 kluster nasional, koordinat pusat, rata-rata jarak, dan jumlah ping berhenti.
   * `reports/ais_cluster2_moving_statistics.csv`: Rincian statistik deskriptif (mean, std, min, median, max) dari kinematika kapal bergerak di Kluster 2.
   * `reports/reconciliation_summary_vs_productiondata.csv`: Tabel pembuktian rekonsiliasi data produksi tahunan vs data bulanan untuk 39 tahun data.
   * `reports/unmatched_leases_summary.csv`: Daftar 29 lease produksi yang tidak memiliki referensi kedalaman air.
   * `reports/production_by_depth_tier.csv` & `annual_production_by_depth_tier.csv`: Agregasi volume produksi migas berdasarkan kategori kedalaman air.

2. **File Metrik Terstruktur Berformat JSON:**
   * `reports/eda_ais_metrics.json`: Menyimpan metrik total record, jumlah MMSI, pencapaian 6 KPI logistik, dan batas lingkup analisis data AIS.
   * `reports/eda_eta_metrics.json`: Menyimpan evaluasi kuantitatif fenomena *capped ETA 72 hours* untuk data nasional dan Kluster 2.
   * `reports/eda_boem_production_metrics.json`: Menyimpan parameter produksi puncak (*peak years*) dan tingkat ketiadaan produksi (*zero hydrocarbon*).
   * `reports/eda_waterdepth_metrics.json`: Menyimpan rincian tingkat kecocokan lease (*match rate 99,27%*) dan distribusi kedalaman air.
   * `reports/eda_productionsum_metrics.json`: Menyimpan evolusi pangsa produksi *deepwater* (melonjak dari 6,01% pada 1985 menjadi 94,09% pada 2023).

3. **Artefak Visualisasi Statistik Berformat PNG:**
   Tersimpan sebanyak 16 gambar visualisasi statistik beresolusi tinggi pada direktori `reports/figures/` (misalnya Gambar `12_ais_vessel_types_overall_vs_cluster2.png`, `13_ais_speed_category_and_sog_distribution.png`, `14_ais_spatial_scatter_density_cluster2.png`, `15_ais_kpi_dashboard_metrics.png`, dan `16_ais_eta_hours_distribution.png`).

### 4.4.3 Pengujian Kualitas Data (*Data Quality Check*)

Pengujian kualitas data (*Data Quality Check*) dilakukan secara komprehensif pada setiap tahapan ETL untuk memvalidasi apakah data memenuhi kriteria kebersihan dan konsistensi sebelum digunakan dalam analisis analitis. Hasil pengujian kualitas data aktual disajikan secara transparan pada Tabel 4.5.

*Tabel 4.5 Matriks Hasil Pengujian Kualitas Data (Data Quality Check) Aktual*

| No. | Objek Pengujian | Metode / Aturan Pengujian | Nilai / Hasil Aktual | Status Validasi | Bukti Teknis & Tindakan ETL |
|:---:|---|---|---|:---:|---|
| **1** | Duplikasi Record Persis AIS | `df.duplicated().sum()` | Ditemukan **29 record duplikat persis** | **WARNING** | `eda_ais_dataset.py#L48`. Terdeteksi pada dataset sumber; wajib dieksekusi `drop_duplicates()` sebelum pemuatan fisik ke tabel fakta. |
| **2** | Duplikasi Kunci Grain AIS | `df.duplicated(subset=['MMSI', 'BaseDateTime']).sum()` | Ditemukan **78 duplicate pairs** pada kombinasi kapal & waktu | **WARNING** | `eda_ais_dataset.py#L51`. Mengindikasikan pengulangan observasi pada grain tersebut; teridentifikasi tetapi belum dinyatakan telah dihapus. |
| **3** | Kelengkapan Atribut Identitas AIS | Pengecekan persentase nilai null pada `IMO`, `CallSign`, `VesselName`, dan `MMSI` | `IMO`: 45,72% null<br>`CallSign`: 11,13% null<br>`VesselName`: 0,22% null<br>`MMSI`: **0,00% null (Lengkap)** | **PASS** | `eda_ais_report.md#L20-L24`. `MMSI` 100% lengkap sehingga valid menjadi *natural key* pembentukan dimensi kapal. Ketiadaan IMO wajar untuk kapal tunda berukuran kecil. |
| **4** | Validitas Rentang Koordinat Spasial AIS | Pengujian batas nilai lintang $[-90, 90]$ dan bujur $[-180, 180]$ | `LAT`: $[0,4608, 50,1069]$<br>`LON`: $[-160,6010, -9,0000]$ | **PASS** | `eda_ais_dataset.py#L54-L56`. Seluruh data berada dalam rentang koordinat global yang valid. |
| **5** | Konsistensi Klasifikasi Kinematika AIS | Pengujian kondisi $\text{KPI 1} + \text{KPI 3} = 100,00\%$ | Moving: 22,33% (96.926 ping)<br>Stopped: 77,67% (337.185 ping)<br>**Total: 100,00%** | **PASS** | `eda_ais_dataset.py#L151-L152`. Anomali awal 101,77% berhasil diperbaiki dengan menggunakan kategori eksplisit `Slow`/`Moderate`/`Fast` untuk Moving dan `Stopped` untuk Stopped. |
| **6** | Evaluasi Pembatasan Nilai ETA AIS | Pengujian frekuensi nilai tepat 72,0 jam (`np.isclose(eta, 72.0)`) | **72,51%** (Nasional)<br>**75,37%** (Kluster 2) bernilai tepat 72 jam | **WARNING** | `eda_ais_eta_distribution.py#L60-L75`. Terbukti terdapat *ceiling effect* buatan pada sistem telemetri sumber. Wajib didokumentasikan sebagai keterbatasan estimasi. |
| **7** | Integritas Kunci Alami BOEM Produksi Bulanan | `df.duplicated(subset=['LEASE_NUMBER', 'PROD_YEAR', 'PROD_MONTH']).sum()` | **0 record duplikat (Unik 100%)** | **PASS** | `eda_boem_production.py#L67-L68`. Kombinasi lease, tahun, dan bulan valid 100% sebagai komposit kunci alami *Fact Production Monthly*. |
| **8** | Kelengkapan Identitas BOEM Produksi Bulanan | Pengecekan nilai null pada kolom `LEASE_NUMBER` | Ditemukan **19 record null** | **WARNING** | `eda_boem_production.py#L61`. Telah ditangani dengan memfilter baris cacat melalui `dropna()`, menyisakan 873.062 baris bersih. |
| **9** | Integritas Kunci BOEM Water Depth | `wd['LEASE_NUMBER'].duplicated().sum()` | **0 duplikat** dari 31.721 baris | **PASS** | `eda_boem_waterdepth.py#L84-L86`. Unik 100%, valid menjadi *business key* dimensi perairan. |
| **10** | Integritas Relasional Lease (Produksi $\to$ Kedalaman) | Uji pencocokan (*join*) antara lease produksi dengan lease kedalaman | **3.954 cocok (99,27%)**<br>29 lease tidak cocok (0,73%) | **PASS** | `eda_boem_waterdepth.py#L120-L125`. Lease yang cocok mencakup **99,961%** total volume minyak historis. |
| **11** | Rekonsiliasi Matematis BOEM Tahunan | Uji keselarasan agregat bulanan terhadap data tahunan makro | Selisih minyak/cairan: **0,0835%**<br>Selisih gas: **0,3191%** | **PASS** | `eda_boem_productionsum.py#L107-L113`. Membuktikan bahwa definisi data konsisten dan terekonsiliasi secara matematis. |
| **12** | Integritas Fisik Data Warehouse di RDBMS | Pemeriksaan ketersediaan skema tabel fisik di basis data | Skema fisik di RDBMS belum dibuat | **NOT IMPLEMENTED** | Port database ditutup; file DDL SQL fisik belum di-deploy ke sistem manajemen basis data. |

### 4.4.4 Evaluasi Hasil Implementasi ETL

Berdasarkan keseluruhan audit implementasi rekayasa data yang telah dilaksanakan, evaluasi capaian implementasi ETL dapat dirangkum ke dalam empat pilar utama sebagaimana disajikan pada Tabel 4.6.

*Tabel 4.6 Evaluasi Status Capaian Implementasi Pipeline ETL*

| Tahapan Pipeline | Status Capaian | Evaluasi Teknis dan Hasil Aktual |
|---|:---:|---|
| **Extract** | **SUCCESS** | Berhasil membaca dan mengekstrak lima dataset mentah (1.098.966 baris AIS, 873.081 baris produksi bulanan, 31.721 baris kedalaman air, dan 78 baris ringkasan tahunan) dengan pemeriksaan checksum MD5 dan pemeriksaan konsistensi salinan input sebagaimana dicatat pada execution log. |
| **Transform** | **SUCCESS** | Berhasil melakukan penanganan 19 baris produksi tanpa LEASE_NUMBER, pemfilteran spasial Kluster 2 Teluk Meksiko (434.111 baris), standardisasi kinematika pergerakan kapal yang menuntaskan anomali 101,77%, evaluasi fenomena pembatasan ETA 72 jam, penyatuan atribut total gas alam, kategorisasi kedalaman air berdasarkan kategori kedalaman yang ditetapkan dalam penelitian, rekonsiliasi data makro, serta perumusan 6 KPI logistik *offshore* berbasis data riil. |
| **Load** | **PARTIAL** | Pemuatan data ke media penyimpanan analitis berbasis berkas (*file-based analytical outputs* berupa berkas CSV, JSON, dan figur visualisasi di direktori `reports/`) telah **BERHASIL**. Namun, pemuatan data fisik ke basis data relasional *Data Warehouse* (`dw_offshore_logistics`) menggunakan skema bintang DDL SQL berstatus **BELUM DIIMPLEMENTASIKAN (NOT IMPLEMENTED)**. |
| **Data Validation** | **CHECKS EXECUTED (ISSUES IDENTIFIED)** | Seluruh prosedur pemeriksaan kualitas data (missing value, duplikasi record, duplikasi grain, validitas koordinat, dan rekonsiliasi relasional) telah berhasil dieksekusi secara otomatis. Namun, hasil pengujian mengidentifikasi beberapa isu kualitas data penting (29 duplikat persis AIS, 78 duplikat grain AIS, dan 19 null lease BOEM) yang terdeteksi tetapi belum dieksekusi pembersihannya pada media penyimpanan fisik Data Warehouse. Keberhasilan pelaksanaan validasi ini tidak berarti data sudah sepenuhnya bersih atau siap dimuat secara langsung ke tabel fisik RDBMS. |

Secara keseluruhan, proyek ini telah berhasil membangun mesin pemrosesan data (*data transformation engine*) yang yang dapat ditelusuri melalui script dan artefak output. Seluruh prosedur pemeriksaan kualitas data telah berhasil dieksekusi (*Validation Checks Executed*), namun hasilnya menggarisbawahi adanya catatan kualitas data yang belum terselesaikan pada level database fisik, khususnya duplikasi record AIS yang baru teridentifikasi dan belum dihapus secara fisik. Oleh karena itu, terdapat pemisahan tegas antara keberhasilan menjalankan proses validasi data dan pencapaian kondisi data yang sepenuhnya bersih (*fully cleaned data*). Pekerjaan lanjutan yang diperlukan untuk menyempurnakan implementasi ini menuju lingkungan produksi adalah implementasi skrip pembersihan duplikasi, penyusunan script DDL fisik, pembuatan mekanisme injeksi data massal (*bulk loader*), serta penyediaan nilai kunci tiruan default (seperti `Lease_Key = -1` untuk menampung 29 lease produksi yang tidak memiliki data kedalaman air) pada basis data relasional *Data Warehouse*.
