# LAPORAN AUDIT KODE DAN STATUS REVISI ETL

**Proyek:** Perancangan Solusi Data Management Terintegrasi — PT Batam Aero Technic  
**Topik analisis:** Offshore Supply Logistics Performance Analysis in Gulf of Mexico  
**Tanggal pembaruan:** 29 November 2026  
**Cakupan:** lima script Python, artefak CSV/JSON, dokumentasi BAB IV, README, dan execution log pada arsip `FINAL_REVIEW_DWBI.zip`.

## 1. Ringkasan Hasil Audit

Audit dilakukan dengan membandingkan source code, output laporan yang tersedia, serta dokumentasi. Source code dan output menjadi acuan utama ketika terdapat perbedaan dengan narasi lama.

Perubahan yang diterapkan pada paket revisi:
1. Menghapus dua alias KPI AIS lama dari script pembentuk JSON dan dari JSON yang tersedia: `KPI_5_Average_Hub_Distance_KM` dan `KPI_6_Offshore_Fleet_Intensity_Pct`. Nama KPI resmi tetap digunakan.
2. Memperbaiki catatan persentase ETA kategori Stopped pada JSON dan script distribusi ETA dari 96,57% menjadi 96,58%, sesuai `eda_eta_metrics.json` dan log eksekusi.
3. Memperbaiki label gas pada output terminal script produksi agar menyebut total `GWG + OWG`, bukan hanya OWG.
4. Mengganti istilah kategori kedalaman yang mengesankan standar regulasi BOEM menjadi kategori kedalaman yang digunakan dalam penelitian.
5. Merevisi BAB IV dan menyamakan salinan di `docs/` dan `reports/`.
6. Menulis ulang README agar mencerminkan status pekerjaan, KPI, struktur paket, script, output, dan batasan implementasi.
7. Memperbarui laporan audit ini berdasarkan kondisi paket setelah revisi.

## 2. Status Script dan Artefak

| File | Fungsi yang terverifikasi dari source | Catatan audit |
|---|---|---|
| `scripts/eda_ais_dataset.py` | Audit AIS, filter Cluster 2, klasifikasi Moving/Stopped, enam KPI, CSV/JSON dan visualisasi | Formula Moving menggunakan `isin(['Slow','Moderate','Fast'])`; alias KPI 5 dan 6 lama dihapus dari payload |
| `scripts/eda_ais_eta_distribution.py` | Audit distribusi ETA dan nilai batas 72 jam, termasuk subset Cluster 2 Moving/Stopped | Median Moving dengan nilai cap 18,788 jam; tanpa nilai tepat 72 jam 18,525 jam |
| `scripts/eda_boem_production.py` | Audit produksi bulanan, pembentukan total gas/liquids, audit 19 baris tanpa lease, agregasi tahunan | Gas adalah GWG + OWG; liquids adalah oil + condensate |
| `scripts/eda_boem_productionsum.py` | Analisis ringkasan tahunan overall/deepwater dan rekonsiliasi | Merge berbasis tahun; perbandingan hanya pada irisan periode |
| `scripts/eda_boem_waterdepth.py` | Kategorisasi kedalaman, pencocokan lease, ringkasan produksi berdasarkan depth tier | Merge divalidasi many-to-one; kategori depth merupakan kategori penelitian |
| `reports/eda_ais_metrics.json` | Hasil AIS dan KPI | Dua nama KPI lama dihapus; nilai resmi tetap |
| `reports/eda_eta_metrics.json` | Hasil distribusi ETA | Catatan Stopped diselaraskan menjadi 96,58% |
| `reports/production_by_depth_tier.csv` | Produksi menurut depth tier | Hanya memuat Shallow dan Deepwater; tidak ada baris Ultra-deepwater |
| `reports/unmatched_leases_summary.csv` | Volume produksi dari lease yang tidak cocok dengan master water depth | Kolom `TOTAL_GAS_MCF` merupakan GWG + OWG |

## 3. Rekonsiliasi KPI AIS

Nilai output yang disertakan:

| KPI | Nilai |
|---|---:|
| Fleet Movement Activity Rate | 22,33% |
| Average Vessel Operating Speed | 5,70 knots |
| Fleet Stopped Activity Ratio | 77,67% |
| Estimated Transit Duration | 18,79 hours |
| Average Destination Distance | 249,68 km |
| Offshore Logistics Fleet Concentration | 55,11% |

KPI 1 menggunakan observasi `Speed_Category` dalam `Slow`, `Moderate`, atau `Fast`, dibagi seluruh 434.111 observasi Cluster 2. KPI 3 menggunakan kategori `Stopped`. Output menunjukkan 96.926 observasi Moving dan 337.185 Stopped; jumlahnya sama dengan 434.111. Kategori missing/tidak dikenal tidak dimasukkan sebagai Moving.

KPI 2 adalah rata-rata SOG untuk observasi Moving dengan `VesselType == 31.0`. Kode tersebut diperlakukan sebagai kode numerik, bukan label OSV/PSV yang telah dikonfirmasi. KPI 4 adalah median ETA untuk Moving Cluster 2, termasuk nilai tepat 72 jam. KPI 5 adalah rata-rata `dist_km` ke pusat matematis Cluster 2 (29.48085803, -92.21208294). KPI 6 adalah proporsi observasi AIS dengan `VesselType == 31.0`, bukan proporsi kapal unik atau ukuran armada aktual.

## 4. Temuan Data Quality dan Batasan

### 4.1 AIS
- Total observasi: 1.098.966.
- Exact duplicate rows: 29.
- Duplikasi pada kombinasi `(MMSI, BaseDateTime)`: 78 duplicate pairs sesuai hasil audit.
- Duplikasi tersebut teridentifikasi, tetapi source code yang disertakan tidak menunjukkan proses deduplikasi yang menghapusnya dari sumber. Karena itu, dokumentasi tidak menyatakan AIS telah bebas duplikasi.
- ETA mencapai nilai 72 jam pada 72,51% data overall, 75,37% Cluster 2, 1,61% Cluster 2 Moving, dan 96,58% Cluster 2 Stopped.
- Median ETA Cluster 2 Moving: 18,788 jam dengan nilai 72 jam disertakan; 18,525 jam jika nilai tepat 72 jam dikecualikan.

### 4.2 BOEM produksi bulanan
- Data mentah: 873.081 baris; data bersih: 873.062 baris.
- Terdapat 19 baris dengan `LEASE_NUMBER` kosong.
- Dampak baris tersebut pada log: 1.759.624 STB oil, 1.932.628 MCF total gas (GWG + OWG), dan 37.098 BBL water.
- Total liquids pada baris tanpa lease adalah 1.759.624 STB, sama dengan oil; output tersebut menunjukkan tidak ada tambahan condensate pada agregat 19 baris tersebut.
- Grain yang didokumentasikan: satu lease per bulan dan tahun.

### 4.3 BOEM water depth
- Master water depth: 31.721 baris; Shallow 19.251 (60,69%), Deepwater 12.441 (39,22%), Ultra-deepwater 29 (0,0914%).
- Lease produksi: 3.983; cocok 3.954; tidak cocok 29.
- Cakupan volume: 99,961% minyak dan 99,776% gas.
- `production_by_depth_tier.csv` hanya berisi Shallow dan Deepwater. File tersebut tidak membuktikan bahwa master tidak memiliki Ultra-deepwater; kategori itu memang ada sebanyak 29 lease di master. Tidak boleh dibuat klaim penyebab tanpa pemeriksaan lease dan volume per lease.
- Batas kategori: Shallow <656 ft; Deepwater 656 hingga <3.281 ft; Ultra-deepwater ≥3.281 ft. Ini adalah kategori penelitian, bukan pernyataan standar regulasi.

### 4.4 Rekonsiliasi produksi
- Data bulanan mencakup 1947–2026.
- Ringkasan tahunan overall dan deepwater mencakup 1985–2023.
- Rekonsiliasi hanya dilakukan pada 1985–2023.
- `OIL_STB` dibanding `LEASE_OIL_PROD` saja: mean absolute difference 12,49%.
- `OIL_STB` dibanding `LEASE_OIL_PROD + LEASE_CONDN_PROD`: 0,0835%.
- `GAS_MCF` dibanding `LEASE_GWG_PROD + LEASE_OWG_PROD`: 0,3191%.
- Nilai tersebut menunjukkan kedekatan, bukan kesamaan mutlak. Deepwater adalah subset overall dan tidak boleh ditambahkan ke overall.

## 5. Implementasi ETL

| Tahap | Status | Dasar |
|---|---|---|
| Extract | SUCCESS pada execution log terdahulu | Script membaca file AIS dan BOEM sesuai path yang ditentukan; log berisi hasil pemeriksaan input |
| Transform | SUCCESS pada execution log terdahulu | Klasifikasi AIS, pengolahan BOEM, agregasi, rekonsiliasi, dan validasi dijalankan pada eksekusi yang dicatat |
| Load ke artefak | SUCCESS | Output analitis tersimpan sebagai CSV, JSON, dan PNG di `reports/` |
| Load ke database fisik | NOT IMPLEMENTED | Tidak ada DDL yang dijalankan, tabel fakta/dimensi fisik, DBMS yang terisi, atau bulk loader pada arsip |
| Status Load ETL keseluruhan | **PARTIAL** | Pemuatan ke file output tidak sama dengan pemuatan ke database warehouse fisik |

Rancangan `Fact_AIS_Movement`, `Fact_Production_Monthly`, `Fact_Production_Annual`, dan dimensi terkait harus dipahami sebagai rancangan konseptual. Belum ada bukti implementasi tabel fisik dan constraint relasional.

## 6. Validasi Revisi Paket

- [x] Nama KPI 5 dan KPI 6 resmi digunakan dalam JSON dan generator script.
- [x] Formula Moving eksplisit berdasarkan `Slow`, `Moderate`, `Fast`.
- [x] Catatan ETA Stopped disesuaikan menjadi 96,58%.
- [x] Label gas missing-lease menyebut total GWG + OWG.
- [x] Istilah depth tier tidak lagi mengklaim sebagai standar regulasi BOEM.
- [x] Dua file BAB IV identik.
- [x] README diperbarui.
- [x] Status Load dinyatakan PARTIAL.
- [ ] Runtime rerun seluruh script pada paket revisi: belum dapat dilakukan karena dataset mentah tidak disertakan dalam arsip yang ditinjau.
- [ ] Pemeriksaan numerik ulang dari raw data: belum dapat dilakukan pada lingkungan audit ini karena file sumber mentah tidak tersedia.

## 7. Masalah yang Masih Terbuka

1. Jalankan ulang lima script menggunakan dataset mentah dan dependensi proyek untuk mengonfirmasi reproducibility pascarevisi.
2. Telusuri 29 lease Ultra-deepwater pada master terhadap data produksi yang cocok untuk memastikan apakah benar tidak ada volume produksi pada kategori tersebut atau terdapat persoalan transformasi/agregasi.
3. Pertimbangkan kebijakan deduplikasi AIS yang eksplisit. Jangan menghapus baris hanya berdasarkan keberadaan duplikasi tanpa aturan pemilihan record yang dapat dipertanggungjawabkan.
4. Implementasikan DDL, database fisik, pemuatan tabel fakta/dimensi, dan validasi integritas relasional jika ruang lingkup proyek mengharuskan Data Warehouse fisik.
5. Pertahankan keterbatasan hubungan AIS–BOEM sampai tersedia batas lease spasial dan metode pencocokan spasial yang tervalidasi.

## 8. Kesimpulan

Paket revisi menyelaraskan dokumentasi dan artefak yang tersedia dengan definisi KPI, batas interpretasi, serta kondisi implementasi ETL yang dapat dibuktikan. Namun, karena data mentah tidak disertakan, audit ini tidak mengklaim telah menjalankan ulang seluruh pipeline. Status Load tetap PARTIAL: hasil transformasi tersedia sebagai file analitis, sedangkan Data Warehouse fisik belum dibangun dan diisi.
