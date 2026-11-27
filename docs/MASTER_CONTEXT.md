# MASTER CONTEXT
# OFFSHORE LOGISTICS PERFORMANCE ANALYSIS
## Data Warehouse & Business Intelligence Project

---

## 1. IDENTITAS DAN KONTEKS PROYEK

Proyek ini merupakan tugas mata kuliah Data Warehouse Business Intelligence (DWBI), Program Studi Sistem Informasi, Semester 5.

**Judul proyek:**

Offshore Supply Logistics Performance Analysis

**Area penelitian:**

Gulf of Mexico, Amerika Serikat.

**Fokus utama:**

Analisis aktivitas transportasi laut sebagai bagian dari sistem logistik offshore, dengan menitikberatkan pada karakteristik pergerakan armada, aktivitas kapal, kecepatan, jarak, estimasi waktu transit, dan distribusi geografis.

Proyek menggunakan pendekatan Data Warehouse, ETL, Data Mining, dan Business Intelligence untuk mengolah data menjadi informasi yang dapat digunakan dalam analisis aktivitas logistik offshore.

---

## 2. SCOPE UTAMA PENELITIAN

### 2.1 Fokus yang Dikunci

Seluruh proyek harus berorientasi pada:

OFFSHORE LOGISTICS

Secara khusus, proyek membahas:

- Marine Transportation
- Offshore Logistics
- Vessel Movement
- Fleet Activity
- Fleet Distribution
- Vessel Operational Speed
- Estimated Transit Duration
- Distance Analysis
- Moving and Stopped Vessel Activity
- Offshore Logistics Performance Indicators
- Logistics Data Warehouse
- Logistics Business Intelligence

Transportasi laut menjadi fokus utama karena merupakan salah satu komponen penting dalam mendukung mobilisasi kebutuhan operasional fasilitas offshore.

### 2.2 Tujuan Penelitian

Menganalisis karakteristik aktivitas transportasi laut dalam mendukung sistem logistik offshore melalui integrasi data pergerakan kapal, karakteristik geografis wilayah offshore, serta data pendukung aktivitas migas untuk menghasilkan indikator analitis yang dapat digunakan dalam evaluasi aktivitas armada dan transportasi laut.

### 2.3 Pertanyaan Utama Penelitian

Penelitian diarahkan untuk menjawab beberapa pertanyaan:

1. Bagaimana karakteristik aktivitas pergerakan armada kapal pada wilayah offshore Gulf of Mexico?
2. Bagaimana distribusi aktivitas kapal berdasarkan wilayah geografis dan karakteristik area offshore?
3. Bagaimana karakteristik kecepatan operasional kapal yang teridentifikasi pada dataset?
4. Bagaimana proporsi aktivitas kapal bergerak dan berhenti?
5. Bagaimana estimasi waktu perjalanan dan jarak terhadap titik tujuan menggambarkan karakteristik transportasi laut?
6. Bagaimana data tersebut dapat diintegrasikan ke dalam Data Warehouse untuk mendukung analisis aktivitas logistik offshore?
7. Bagaimana informasi tersebut dapat disajikan melalui dashboard Business Intelligence?

---

## 3. BATAS PENELITIAN

### 3.1 In Scope

Hal-hal yang menjadi bagian dari penelitian:

- Analisis aktivitas transportasi laut.
- Analisis pergerakan armada kapal.
- Distribusi geografis aktivitas kapal.
- Analisis kecepatan kapal.
- Analisis aktivitas kapal bergerak dan berhenti.
- Analisis estimasi waktu transit.
- Analisis jarak kapal terhadap titik tujuan yang tersedia pada dataset.
- Analisis karakteristik kapal.
- Identifikasi area aktivitas armada.
- Penggunaan data geografis offshore sebagai konteks logistik.
- Penggunaan data produksi migas sebagai konteks aktivitas wilayah offshore.
- Penggunaan water depth untuk memahami karakteristik area operasional.
- Data Warehouse untuk menyimpan dan mengintegrasikan data.
- ETL untuk proses ekstraksi, transformasi, dan pemuatan data.
- Data Mining untuk mengidentifikasi pola aktivitas transportasi yang relevan.
- Dashboard KPI untuk analisis aktivitas armada dan transportasi offshore.

### 3.2 Out of Scope

Hal-hal yang tidak menjadi fokus penelitian:

- Analisis reservoir.
- Eksplorasi geologi.
- Analisis drilling performance.
- Prediksi produksi minyak dan gas.
- Analisis teknis pengeboran.
- Analisis ekonomi dan finansial industri migas.
- Analisis keseluruhan supply chain migas.
- Perhitungan volume cargo aktual.
- Identifikasi barang yang diangkut.
- Perhitungan biaya pengiriman aktual.
- Konsumsi bahan bakar aktual.
- Evaluasi ketepatan waktu pengiriman berdasarkan jadwal shipment.
- Evaluasi keberhasilan delivery berdasarkan bukti penerimaan barang.
- Prediksi kebutuhan material offshore tanpa data demand yang memadai.

Jika suatu analisis tidak mendukung tujuan logistik, analisis tersebut tidak perlu dimasukkan hanya karena datanya tersedia.

---

## 4. PERAN DATASET DALAM PENELITIAN

Prinsip utama:

AIS merupakan sumber data utama untuk analisis aktivitas transportasi laut.

Dataset BOEM berfungsi sebagai data pendukung untuk memberikan konteks geografis, karakteristik area offshore, dan gambaran aktivitas produksi pada wilayah yang berkaitan dengan operasi offshore.

Data pendukung tidak boleh menggeser fokus penelitian dari logistik.

### 4.1 AIS Vessel Tracking Data

Peran:

SUMBER DATA UTAMA LOGISTIK

Digunakan untuk:

- Mengidentifikasi aktivitas armada.
- Menganalisis posisi kapal.
- Mengidentifikasi pergerakan kapal.
- Mengukur kecepatan kapal.
- Mengidentifikasi aktivitas berhenti.
- Menganalisis distribusi kapal.
- Menghitung estimasi jarak.
- Menggunakan atribut ETA sebagai estimasi yang tersedia.
- Menganalisis karakteristik aktivitas transportasi laut.

AIS menjadi sumber utama Fact Table karena berisi observasi aktivitas kapal.

### 4.2 BOEM Geospatial Data

Peran:

KONTEKS GEOGRAFIS OFFSHORE

Digunakan untuk:

- Memberikan referensi wilayah offshore.
- Mengidentifikasi area lease atau wilayah operasional.
- Mendukung analisis spasial aktivitas kapal.
- Menjadi referensi geografis untuk integrasi AIS.
- Membantu memahami distribusi aktivitas transportasi laut terhadap area offshore.

BOEM geospatial tidak dijadikan objek utama penelitian.

### 4.3 BOEM Water Depth

Peran:

KARAKTERISTIK AREA OPERASIONAL

Digunakan untuk:

- Mengetahui kedalaman perairan.
- Mengelompokkan karakteristik area.
- Memberikan konteks terhadap lokasi aktivitas armada.
- Mendukung analisis geografis offshore.

Water depth tidak digunakan untuk membuat kesimpulan teknis mengenai kemampuan kapal, risiko navigasi, atau performa operasional tanpa data pendukung yang sesuai.

### 4.4 BOEM Production Data

Peran:

KONTEKS AKTIVITAS WILAYAH OFFSHORE

Digunakan untuk:

- Memberikan gambaran aktivitas produksi migas pada wilayah offshore.
- Memberikan konteks mengenai karakteristik area operasi.
- Mendukung interpretasi geografis aktivitas logistik.
- Menjadi data pendukung pada dashboard atau analisis area.

Produksi migas tidak menjadi KPI utama dan tidak menjadi target prediksi Data Mining.

---

## 5. DATASET YANG DIGUNAKAN

### 5.1 AIS Dataset

File:

processed_AIS_dataset.csv

Karakteristik berdasarkan hasil EDA terakhir:

- 1.098.966 records
- 28 columns
- 12.783 unique MMSI
- Periode observasi: 31 Maret 2022
- Observasi mencakup 24 jam UTC
- Cluster 2: 434.111 records
- Cluster 2 mencakup sekitar 39,50% dari keseluruhan observasi AIS
- Cluster 2: 3.513 unique ships
- VesselType 31 pada Cluster 2: 239.257 pings
- Kontribusi VesselType 31 pada Cluster 2: 55,11%
- Destination center Cluster 2:
  - Latitude: 29.4809
  - Longitude: -92.2121

Cluster 2 menjadi area yang relevan untuk analisis aktivitas offshore Gulf of Mexico.

Catatan:

- Dataset hanya mencakup sampel satu hari.
- Data ini tidak dapat digunakan untuk menyimpulkan tren bulanan atau tahunan.
- ETA_hours memiliki nilai maksimum 72 jam pada sekitar 72,5% records.
- Banyak nilai ETA_hours yang mencapai batas 72 jam, terutama pada kapal berhenti.
- ETA_hours harus dievaluasi sebelum digunakan sebagai indikator transit.
- VesselType 31 perlu dipastikan berdasarkan definisi kode AIS yang digunakan sumber dataset.
- Kategori kapal tidak boleh langsung diasumsikan sebagai offshore supply vessel sebelum mapping type tervalidasi.

### 5.2 BOEM Production Data

File:

mv_productiondata.txt

Hasil EDA terakhir:

- 873.081 records
- 10 columns
- 19 missing values pada LEASE_NUMBER/TRIM_LEASE_NUM
- Tidak ditemukan exact duplicate berdasarkan pemeriksaan terakhir.
- Tidak ditemukan duplicate business key berdasarkan LEASE_NUMBER, PROD_YEAR, PROD_MONTH.
- PROD_MONTH valid pada rentang 1–12.
- Nilai produksi tidak menunjukkan nilai negatif.
- Sekitar 119.661 records memiliki seluruh nilai produksi fluida nol.

Dataset digunakan untuk memberikan konteks produksi wilayah offshore.

Data produksi tidak boleh menjadi pusat pembahasan proyek.

### 5.3 BOEM Water Depth

File:

mv_production_waterdepth.txt

Hasil EDA terakhir:

- 31.721 records
- 2 columns
- Tidak terdapat missing values.
- Tidak terdapat duplicate records.
- Tidak ditemukan kedalaman negatif.
- MAX_WTR_DPTH menggunakan satuan feet.

Kategorisasi kedalaman untuk analisis:

- Shallow: kurang dari 200 meter.
- Deepwater: 200 hingga 1.000 meter.
- Ultra-deepwater: 1.000 meter atau lebih.

Kategori tersebut merupakan pengelompokan analitis proyek. Definisi deepwater secara resmi dapat berbeda, sehingga tidak boleh menyamakan kategori analitis dengan definisi regulasi.

Dataset digunakan sebagai dimensi atau atribut geografis pendukung.

### 5.4 BOEM Production Summary

Files:

mv_productionsum.txt

mv_productionsumwd.txt

Karakteristik:

- 39 records.
- Rentang tahun 1985–2023.
- 3 columns:
  - PROD_YEAR
  - OIL_STB
  - GAS_MCF

Dataset digunakan untuk memberikan konteks historis kontribusi produksi pada area deepwater.

Data tidak digunakan untuk prediksi produksi atau analisis performa industri migas.

---

## 6. BALANCED SCORECARD

Perspektif yang digunakan:

INTERNAL BUSINESS PROCESS

Alasan:

Penelitian berfokus pada aktivitas internal proses transportasi laut yang mendukung operasional offshore, khususnya aktivitas armada, karakteristik pergerakan, kecepatan, jarak, dan estimasi waktu perjalanan.

Proyek mengevaluasi indikator proses transportasi berdasarkan data observasi yang tersedia.

Penelitian tidak menggunakan perspektif Financial, Customer, atau Learning and Growth sebagai perspektif utama karena keterbatasan data dan fokus proyek.

---

## 7. KEY PERFORMANCE INDICATORS (KPI)

KPI diarahkan untuk mengevaluasi aktivitas transportasi laut.

### KPI 1. Fleet Movement Activity Rate

Formula:

Moving Pings / Total Pings × 100%

Tujuan:

Mengukur proporsi observasi kapal yang teridentifikasi bergerak pada area analisis.

Interpretasi:

Memberikan gambaran intensitas aktivitas pergerakan armada berdasarkan observasi AIS.

### KPI 2. Average Vessel Operating Speed

Formula:

Average SOG of selected moving vessels

Tujuan:

Mengukur rata-rata kecepatan kapal pada observasi yang memenuhi kriteria pergerakan.

Interpretasi:

Memberikan gambaran karakteristik kecepatan transportasi laut.

### KPI 3. Fleet Stopped Activity Ratio

Formula:

Stopped Pings / Total Pings × 100%

Tujuan:

Mengukur proporsi observasi kapal yang teridentifikasi berhenti.

Interpretasi:

Memberikan gambaran aktivitas kapal berhenti berdasarkan AIS.

Kapal berhenti tidak selalu berarti idle, menunggu, mengalami keterlambatan, atau tidak produktif. Data AIS tidak selalu dapat menjelaskan alasan kapal berhenti.

### KPI 4. Estimated Transit Duration

Formula:

Median ETA_hours dari observasi kapal bergerak yang valid.

Tujuan:

Menggambarkan estimasi waktu perjalanan berdasarkan atribut ETA yang tersedia.

Interpretasi:

Digunakan sebagai indikator estimasi transit, bukan waktu pengiriman aktual.

Keterbatasan:

ETA_hours memiliki indikasi ceiling atau cap 72 jam. Validasi distribusi dan nilai capped harus dilakukan sebelum KPI digunakan.

### KPI 5. Average Destination Distance

Formula:

Average dist_km pada records yang valid.

Tujuan:

Mengukur rata-rata jarak kapal terhadap titik tujuan berdasarkan dataset.

Interpretasi:

Memberikan gambaran karakteristik jarak aktivitas transportasi laut.

Keterbatasan:

Perlu memastikan dist_km merupakan jarak terhadap destination atau referensi yang benar, bukan otomatis jarak aktual perjalanan kapal.

### KPI 6. Offshore Logistics Fleet Concentration

Formula awal:

VesselType 31 Pings / Total Pings Cluster 2 × 100%

Tujuan:

Mengukur proporsi aktivitas VesselType 31 pada cluster yang menjadi area analisis.

Interpretasi:

Menggambarkan konsentrasi observasi kategori kapal tersebut di area penelitian.

Catatan:

Nama VesselType 31 harus dikonfirmasi menggunakan mapping kode kapal yang benar. KPI ini mengukur konsentrasi aktivitas berdasarkan kategori AIS, bukan jumlah pengiriman logistik.

---

## 8. CATATAN VALIDASI KPI

Hasil sebelumnya:

- Moving Activity Rate: 24,10%
- Stopped Ping Ratio: 77,67%

Jika kedua indikator menggunakan denominator dan kategori yang sama, totalnya mencapai 101,77%.

Hal ini menunjukkan formula, filter, subset, atau klasifikasi moving/stopped belum konsisten.

Tindakan yang harus dilakukan sebelum KPI final:

1. Memeriksa definisi moving.
2. Memeriksa definisi stopped.
3. Memastikan moving dan stopped menggunakan denominator yang sama.
4. Memeriksa filter VesselType dan Cluster.
5. Memeriksa apakah kategori tertentu dapat overlap.
6. Menghitung ulang KPI.
7. Mendokumentasikan definisi KPI yang telah tervalidasi.

Angka lama tidak boleh langsung dipakai sebagai final sebelum validasi selesai.

---

## 9. DATA WAREHOUSE

Data Warehouse dirancang untuk mendukung analisis aktivitas logistik offshore.

### 9.1 Fokus Model

Grain utama yang direkomendasikan:

Satu record fact merepresentasikan satu observasi AIS kapal pada waktu tertentu.

Grain tersebut harus dipertahankan secara konsisten pada proses ETL, tabel fakta, dan dashboard.

### 9.2 Kandidat Fact Table

Fact_Vessel_Activity

Measures dan atribut analitis yang relevan dapat mencakup:

- Ping count atau observation count.
- SOG.
- Distance.
- ETA hours.
- Moving indicator.
- Stopped indicator.
- Vessel activity indicator.
- Koordinat observasi.

Measures harus ditentukan berdasarkan ketersediaan, kualitas, dan definisi data yang tervalidasi.

### 9.3 Kandidat Dimension Tables

Dim_Vessel

Informasi identitas dan kategori kapal.

Dim_Date

Informasi tanggal observasi.

Dim_Time

Informasi jam observasi.

Dim_Geography

Informasi lokasi, cluster, koordinat, atau area geografis.

Dim_Destination

Informasi tujuan kapal jika atribut tersedia dan dapat distandardisasi.

Dim_Offshore_Area

Informasi wilayah offshore atau lease yang dapat dikaitkan secara geospasial.

Dim_Water_Depth

Informasi kedalaman perairan sebagai atribut pendukung geografis.

Dim_Vessel_Status

Kategorisasi aktivitas kapal, seperti moving dan stopped, jika valid.

Dimensi final tidak boleh ditentukan hanya berdasarkan daftar di atas. Struktur harus ditinjau terhadap dataset, grain, kebutuhan KPI, dan kemungkinan implementasi SQL.

### 9.4 Prinsip Star Schema

- Fact table berisi aktivitas kapal.
- Dimension table memberikan konteks terhadap aktivitas kapal.
- Model mendukung analisis berdasarkan waktu, kapal, lokasi, aktivitas, dan karakteristik area.
- Hindari memasukkan data yang tidak mendukung KPI.
- Hindari membuat terlalu banyak dimension table tanpa kebutuhan analitis.
- Gunakan foreign key yang konsisten.
- Perhatikan integrasi data geospasial yang tidak memiliki key langsung dengan AIS.
- Jangan mengasumsikan AIS dan BOEM memiliki relasi langsung berdasarkan LEASE_NUMBER.
- Integrasi geografis harus memiliki metode spasial yang dapat dijelaskan dan divalidasi.

---

## 10. ETL

ETL terdiri dari:

### Extract

Mengambil data dari sumber:

- AIS
- BOEM production
- BOEM water depth
- BOEM geospatial
- BOEM production summary

### Transform

Transformasi diarahkan untuk kebutuhan logistik:

- Data cleansing.
- Validasi tipe data.
- Penanganan missing values.
- Penanganan duplikasi.
- Standardisasi identitas kapal.
- Standardisasi waktu.
- Validasi koordinat.
- Validasi speed.
- Validasi ETA.
- Pengategorian aktivitas moving dan stopped.
- Perhitungan jarak.
- Penyesuaian data geografis.
- Penggabungan data pendukung.
- Validasi hasil transformasi.

### Load

Memuat hasil transformasi ke dalam Data Warehouse.

Proses loading harus:

- Mempertahankan grain fact table.
- Menghindari duplikasi.
- Menjaga integritas foreign key.
- Memvalidasi row count.
- Memvalidasi hasil transformasi.
- Memastikan data siap digunakan untuk analisis KPI.

Raw data harus tetap dipertahankan.

Tidak boleh mengubah atau menimpa file original.

---

## 11. DATA MINING

Data Mining harus tetap berhubungan dengan logistik.

Tujuan:

Mengidentifikasi pola aktivitas armada atau karakteristik transportasi laut berdasarkan observasi AIS.

Kandidat analisis:

- Clustering karakteristik aktivitas kapal.
- Segmentasi pola pergerakan armada.
- Kategorisasi karakteristik speed.
- Analisis karakteristik moving dan stopped.
- Identifikasi pola spasial aktivitas.
- Analisis faktor yang berkaitan dengan karakteristik aktivitas kapal.

Pemilihan model harus berdasarkan relevansi terhadap objective dan ketersediaan data.

Jangan membuat prediksi:

- Oil production.
- Gas production.
- Delivery delay.
- Cargo demand.
- Shipping success.
- Fuel consumption.

Kecuali dataset tambahan yang valid tersedia dan scope penelitian disetujui untuk diperluas.

Karena AIS yang digunakan merupakan observasi satu hari, interpretasi Data Mining harus dibatasi pada pola dalam dataset tersebut, bukan generalisasi perilaku armada sepanjang tahun.

---

## 12. DASHBOARD BUSINESS INTELLIGENCE

Dashboard harus berorientasi pada:

OFFSHORE LOGISTICS ACTIVITY

Kandidat halaman dashboard:

### Page 1. Logistics Overview

- Total vessel observations.
- Unique vessels.
- Moving Activity Rate.
- Stopped Activity Ratio.
- Average Vessel Operating Speed.
- Estimated Transit Duration.
- Average Destination Distance.

### Page 2. Fleet Activity

- Moving versus stopped activity.
- Vessel category distribution.
- Activity distribution by time.
- Fleet concentration.

### Page 3. Spatial Logistics Analysis

- Vessel activity map.
- Geographic cluster.
- Destination distribution.
- Offshore area context.
- Water depth context.

### Page 4. Logistics Performance Analysis

- KPI comparison.
- Vessel speed distribution.
- Estimated transit distribution.
- Distance distribution.
- Activity patterns.

BOEM production dapat ditampilkan sebagai konteks tambahan jika benar-benar mendukung interpretasi logistik.

Produksi tidak boleh mendominasi dashboard.

---

## 13. STRUKTUR LAPORAN FINAL

### BAB I
PERUMUSAN OBJECTIVE, BALANCED SCORECARD, DAN KPI

1.1 Latar Belakang

1.2 Objective

1.3 Perspektif Balanced Scorecard

1.4 Key Performance Indicator

Fokus: masalah dan kebutuhan analisis aktivitas logistik offshore.

### BAB II
ANALISIS SUMBER DATA & EXPLORATORY DATA ANALYSIS (EDA)

2.1 Data Geospasial Infrastruktur Offshore BOEM

2.2 Data Operasional Lapangan Migas Equinor Volve

2.3 Data Pendukung Logistik Offshore

2.4 Exploratory Data Analysis (EDA)

2.5 Hasil Exploratory Data Analysis (EDA)

Fokus: memahami sumber data, kualitas data, karakteristik data, dan relevansinya terhadap logistik.

Catatan: Subbab Equinor Volve perlu diverifikasi. Jika dataset yang digunakan tidak benar-benar berasal dari Volve, nama subbab dan pembahasannya harus disesuaikan dengan sumber aktual.

### BAB III
PERANCANGAN & IMPLEMENTASI STAR SCHEMA

3.1 Penentuan Grain & Proses Bisnis

3.2 Definisi Tabel Fakta & Measures

3.3 Definisi Tabel Dimensi

3.4 Diagram Star Schema

3.5 Implementasi Data Definition Language (DDL)

Fokus: membangun model Data Warehouse untuk analisis aktivitas transportasi laut.

### BAB IV
IMPLEMENTASI EXTRACT, TRANSFORM, LOAD (ETL)

4.1 Alur & Tools ETL

4.2 Tahap Extract

4.3 Tahap Transform

4.4 Tahap Load & Validasi Data Warehouse

Fokus: mengintegrasikan data kapal dan data pendukung ke dalam Data Warehouse.

### BAB V
IMPLEMENTASI DATA MINING PREDIKTIF

5.1 Tujuan Pemodelan & Keterkaitan dengan KPI

5.2 Persiapan Data (Data Preprocessing)

5.3 Pemodelan & Evaluasi Performa

5.4 Interpretasi Insight Prediktif

Fokus: identifikasi pola aktivitas transportasi laut.

Metode harus dipilih berdasarkan data, bukan dipaksakan.

### BAB VI
PERANCANGAN DASHBOARD KPI & EVALUASI CAPAIAN

6.1 Rancangan Visualisasi Dashboard

6.2 Tampilan Dashboard Interaktif

6.3 Evaluasi Pencapaian KPI

Fokus: visualisasi indikator aktivitas logistik offshore.

### BAB VII
PEMBAGIAN TUGAS ANGGOTA TIM

7.1 Matriks Kontribusi Anggota

### LAMPIRAN

Bukti Penggunaan AI

- Ringkasan Pemanfaatan AI per Tahapan.
- Tautan Percakapan.
- File Ekspor Percakapan.
- Dokumentasi penggunaan AI.

---

## 14. WORKSPACE DAN STRUKTUR FOLDER

Lokasi workspace:

/Users/mirrai/Documents/Afandi/KULIAH/SEMESTER 5/Data Warehouse Business Intelligence/tubes

Struktur:

tubes/
├── data/
│   ├── raw/
│   │   ├── boem/
│   │   └── ais/
││   └── processed/
├── notebooks/
├── scripts/
├── database/
├── dashboard/
├── reports/
├── docs/
├── mv_production_waterdepth.txt
├── mv_productiondata.txt
├── mv_productionsum.txt
├── mv_productionsumwd.txt
└── processed_AIS_dataset.csv

Pengembangan dilakukan melalui Visual Studio Code pada MacBook Air M2 16GB.

Python digunakan untuk EDA, data processing, ETL, analisis, dan kebutuhan implementasi lain yang relevan.

---

## 15. EDA YANG SUDAH DILAKUKAN

Script EDA yang telah dibuat:

- eda_boem_production.py
- eda_boem_waterdepth.py
- eda_boem_productionsum.py
- eda_ais_dataset.py

Report:

- eda_production_report.md
- eda_waterdepth_report.md
- eda_productionsum_report.md
- eda_ais_report.md

Metrics JSON:

- eda_boem_production_metrics.json
- eda_waterdepth_metrics.json
- eda_productionsum_metrics.json
- eda_ais_metrics.json

Visualisasi:

- BOEM Production Analysis.
- Water Depth Analysis.
- Production by Depth Tier.
- Deepwater Contribution.
- AIS Vessel Distribution.
- AIS Speed Analysis.
- AIS Spatial Distribution.
- AIS KPI Overview.

EDA telah dilakukan pada dataset yang tersedia. EDA tidak perlu diulang kecuali ditemukan kesalahan, data berubah, atau diperlukan untuk validasi lanjutan.

Workspace terbaru menjadi sumber kebenaran utama.

Jangan menggunakan hasil EDA lama dari Google Colab jika angkanya berbeda dengan hasil workspace terbaru.

---

## 16. KETERBATASAN PENELITIAN

Seluruh hasil harus mempertimbangkan batasan berikut:

1. AIS hanya mencakup periode observasi satu hari.
2. Data AIS merupakan telemetry kapal, bukan transaksi shipment.
3. Dataset tidak menyediakan informasi cargo secara lengkap.
4. Dataset tidak menyediakan volume pengiriman aktual.
5. Dataset tidak menyediakan biaya logistik aktual.
6. Dataset tidak menyediakan konsumsi bahan bakar aktual.
7. Dataset tidak menyediakan jadwal pengiriman aktual.
8. Dataset tidak menyediakan bukti actual delivery.
9. ETA_hours memiliki indikasi batas nilai 72 jam.
10. Data BOEM tidak secara otomatis memiliki relasi langsung dengan MMSI AIS.
11. Hubungan spasial antara kapal dan area lease harus divalidasi.
12. Data produksi migas hanya memberikan konteks aktivitas wilayah, bukan pengukuran kebutuhan logistik langsung.
13. KPI moving dan stopped harus divalidasi agar definisi dan denominator konsisten.
14. VesselType harus diverifikasi sebelum digunakan untuk menyimpulkan fungsi kapal.
15. Hasil analisis tidak boleh digeneralisasikan menjadi performa seluruh armada offshore tanpa dukungan data tambahan.

---

## 17. PRINSIP PENGERJAAN PROYEK

Setiap pekerjaan selanjutnya harus mengikuti prinsip:

1. Logistik tetap menjadi fokus utama.
2. Jangan memperluas scope tanpa alasan akademis dan persetujuan.
3. Jangan menjadikan produksi migas sebagai topik utama.
4. Jangan mengarang data, angka, relasi, atau insight.
5. Gunakan dataset aktual dari workspace.
6. Raw data tidak boleh dimodifikasi atau ditimpa.
7. Gunakan hasil EDA terbaru sebagai dasar.
8. Periksa script dan report sebelum mengulangi analisis.
9. Pertahankan reproducibility.
10. Setiap KPI harus mempunyai definisi, formula, denominator, filter, dan interpretasi yang jelas.
11. Setiap insight harus didukung data.
12. Setiap model Data Mining harus relevan dengan logistik.
13. Setiap dashboard harus mendukung evaluasi aktivitas transportasi laut.
14. Jangan mengklaim shipment performance jika dataset tidak mengukur transaksi pengiriman.
15. Jangan melakukan seluruh tahap secara sekaligus.
16. Kerjakan secara bertahap dan berikan checkpoint untuk validasi.

---

## 18. METODE PENDAMPINGAN

Saat membantu proyek:

- Jelaskan menggunakan bahasa yang mudah dipahami mahasiswa Sistem Informasi.
- Gunakan bahasa akademis saat menyusun laporan.
- Berikan penjelasan teknis yang realistis.
- Hindari asumsi yang tidak didukung data.
- Bantu pengguna memahami proses sehingga dapat menjelaskan hasil kepada dosen.
- Untuk coding, berikan kode yang dapat disalin dan dijalankan.
- Jangan mengubah struktur folder tanpa kebutuhan.
- Periksa file aktual sebelum menyarankan perubahan.
- Jangan mengulang pekerjaan yang sudah selesai.
- Jangan melanjutkan ke tahap berikutnya sebelum tahap saat ini cukup tervalidasi.
- Jika terdapat kesalahan metodologi, sampaikan secara langsung.
- Jika suatu ide tidak relevan terhadap logistik, rekomendasikan untuk tidak digunakan.

---

## 19. ROADMAP PROYEK

Status saat ini:

BAB I: Draft telah disusun.

BAB II: EDA telah dilakukan. Penyusunan hasil dan finalisasi pembahasan masih berlangsung.

Tahapan selanjutnya:

1. Finalisasi BAB II.
2. Validasi sumber data dan KPI.
3. Perancangan grain dan proses bisnis BAB III.1.
4. Perancangan Fact Table dan Measures.
5. Perancangan Dimension Tables.
6. Finalisasi Star Schema.
7. Implementasi DDL.
8. ETL.
9. Validasi Data Warehouse.
10. Data Mining.
11. Dashboard BI.
12. Evaluasi KPI.
13. Dokumentasi pembagian tugas.
14. Finalisasi laporan dan lampiran AI.

---

## 20. PROJECT SCOPE LOCK

Keputusan final mengenai arah penelitian:

Proyek ini merupakan penelitian Data Warehouse dan Business Intelligence yang berfokus pada Offshore Logistics Performance Analysis, khususnya aktivitas transportasi laut yang mendukung operasi offshore di Gulf of Mexico.

Analisis utama dilakukan terhadap aktivitas pergerakan armada kapal menggunakan data AIS, meliputi karakteristik pergerakan, kecepatan, aktivitas moving dan stopped, distribusi geografis, jarak, serta estimasi waktu transit.

Data BOEM mengenai wilayah geografis, kedalaman perairan, dan produksi migas digunakan sebagai data pendukung untuk memberikan konteks terhadap area aktivitas offshore.

Seluruh proses Data Warehouse, ETL, Data Mining, KPI, dan dashboard diarahkan untuk mendukung analisis logistik offshore.

Penelitian tidak diarahkan menjadi penelitian produksi migas, eksplorasi geologi, drilling, maupun supply chain migas secara keseluruhan.

Logistik merupakan objek utama.

Transportasi laut dan aktivitas armada merupakan fokus analisis.

Data BOEM merupakan konteks pendukung.

Data Warehouse, Data Mining, dan Business Intelligence merupakan pendekatan untuk mengolah dan menganalisis informasi tersebut.

--- 

MASTER CONTEXT INI MENJADI ACuan UTAMA UNTUK SELURUH PEKERJAAN PROYEK SELANJUTNYA.