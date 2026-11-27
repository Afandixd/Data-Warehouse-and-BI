# AGENTS.md — Brief untuk AI Assistant

Kamu sedang membantu tim mahasiswa Sistem Informasi mengerjakan Tugas Besar Data Warehouse & Business Intelligence: **Offshore Logistics Performance Analysis (Gulf of Mexico)**.

**Urutan baca:**
1. `docs/MASTER_CONTEXT.md`: acuan utama scope, tujuan, KPI, struktur laporan, dan prinsip kerja.
2. File ini: keputusan dan temuan **terbaru** (per 27 November 2026). Jika bertentangan dengan master context, **file ini yang berlaku**.

---

## 1. Ringkasan Proyek

- **Objek utama:** logistik offshore, khususnya aktivitas transportasi laut (pergerakan armada, kecepatan, moving/stopped, jarak, estimasi transit, distribusi geografis).
- **Sumber data utama:** AIS, `processed_AIS_dataset.csv` (1.098.966 record, 28 kolom, 12.783 MMSI unik, 31 Maret 2022, 24 jam UTC).
- **Data pendukung (konteks saja):** BOEM, yaitu produksi migas, water depth, dan ringkasan produksi tahunan.
- **Perspektif Balanced Scorecard:** Internal Business Process.
- **Area analisis:** Cluster 2 (`dest_cluster == 2`), 434.111 record (39,50%), 3.513 kapal unik, pusat tujuan (29,4809; −92,2121) di sekitar pesisir selatan Louisiana.

## 2. Aturan Wajib

1. Logistik tetap fokus utama. Produksi migas **bukan** topik utama, bukan KPI, dan bukan target prediksi.
2. **Jangan mengarang** angka, relasi, atau insight. Semua angka harus berasal dari output script.
3. **Raw data tidak boleh diubah atau ditimpa.** Hasil transformasi disimpan sebagai file baru di `data/processed/`.
4. Jangan mengubah struktur folder tanpa alasan kuat.
5. Kerjakan **bertahap** dan beri checkpoint validasi. Jangan lompat ke tahap berikutnya sebelum tahap sekarang tervalidasi.
6. Jangan mengklaim performa pengiriman (on-time delivery, volume cargo, biaya, BBM). AIS adalah telemetri kapal, bukan transaksi shipment.
7. AIS dan BOEM **tidak punya kunci relasi langsung** (AIS tidak punya LEASE_NUMBER, BOEM tidak punya MMSI). Integrasi hanya boleh lewat metode spasial yang bisa dijelaskan dan divalidasi.
8. Kalau ada kesalahan metodologi, sampaikan langsung.
9. Penjelasan untuk tim memakai Bahasa Indonesia yang mudah dipahami. Teks laporan memakai bahasa akademis.

## 3. Keputusan Terbaru (menggantikan master context)

### Struktur BAB II (final)
- 2.1 Data Geospasial Infrastruktur Offshore BOEM
- 2.2 **Data Produksi dan Kedalaman Perairan Wilayah Offshore BOEM** (BUKAN "Equinor Volve": Volve ada di Laut Utara dan tidak dipakai)
- 2.3 **Data Aktivitas Transportasi Laut AIS** (AIS = sumber utama, bukan "data pendukung")
- 2.4 Exploratory Data Analysis
- 2.5 Hasil EDA: 2.5.1 AIS → 2.5.2 Water Depth → 2.5.3 Produksi → 2.5.4 Ringkasan Produksi → 2.5.5 Ringkasan & Relevansi

### Nama resmi KPI (wajib konsisten di semua bab)
| KPI | Nama | Formula |
|---|---|---|
| 1 | Fleet Movement Activity Rate | Moving Pings / Total Pings × 100% |
| 2 | Average Vessel Operating Speed | Rata-rata SOG observasi kapal bergerak |
| 3 | Fleet Stopped Activity Ratio | Stopped Pings / Total Pings × 100% |
| 4 | Estimated Transit Duration | Median ETA_hours observasi bergerak yang valid |
| 5 | Average Destination Distance | Rata-rata dist_km pada record valid |
| 6 | Offshore Logistics Fleet Concentration | VesselType 31 Pings / Total Pings Cluster 2 × 100% |

Jangan pakai nama lama: Average Hub Distance, Offshore Fleet Intensity, Moving Activity Rate, Stopped Ping Ratio.

### Status KPI: BELUM FINAL
Hasil awal: KPI1 24,10% | KPI2 5,41 knot | KPI3 77,67% | KPI4 19,91 jam | KPI5 249,68 km | KPI6 55,11%.
**KPI1 + KPI3 = 101,77%.** Artinya definisi moving/stopped, filter, atau denominator belum konsisten. Angka ini tidak boleh dipakai sebagai capaian final sebelum divalidasi.

## 4. Temuan EDA Penting

**ETA_hours (punya batas atas / ceiling 72 jam):**
- 72,51% seluruh record (796.842) bernilai tepat 72 jam; di Cluster 2: 75,37% (327.210).
- Di Cluster 2: 97,10% observasi SOG = 0 **dan 42,71% observasi SOG > 0** bernilai 72 jam. Jadi batas ini **tidak hanya** terjadi pada kapal berhenti.
- Median Cluster 2 tanpa nilai 72 jam = 20,22 jam. Membuang nilai 72 jam membuat median **bias ke bawah**, sehingga KPI 4 harus dilaporkan bersama proporsi nilai yang terkena batas.
- Sumber: `scripts/eda_ais_eta_distribution.py` → `reports/eda_eta_metrics.json`, `reports/figures/16_ais_eta_hours_distribution.png`.

**AIS lainnya:**
- Duplikasi: 29 record exact duplicate; 78 record dengan kombinasi MMSI + BaseDateTime ganda. Harus ditangani di ETL karena grain = satu observasi kapal pada satu waktu.
- VesselType 31: 400.328 record (36,43%) overall; 239.257 (55,11%) di Cluster 2. **Di standar AIS (ITU), kode 31 = towing.** Jangan disebut "offshore supply vessel".
- Kolom hasil olahan sebelumnya: `dest_cluster`, `dist_km`, `ETA_hours`. Definisinya belum terdokumentasi.
- `dist_km` = jarak posisi kapal ke titik referensi, **bukan** jarak tempuh aktual.

**BOEM:**
- Produksi: 873.081 record, 19 tanpa LEASE_NUMBER, 119.661 (13,71%) seluruh produksi nol.
- Water depth: 31.721 record; 3.954 dari 3.983 lease produksi cocok (29 tidak cocok, 0,73%).
- **Curiga:** MAX_WTR_DPTH maksimum 3.402 (dianggap feet ≈ 1.037 m), terlalu dangkal untuk deepwater GoM. Satuannya perlu dicek.
- Kategori kedalaman proyek (analitis, bukan definisi resmi): Shallow < 200 m; Deepwater 200 – < 1.000 m; Ultra-deepwater ≥ 1.000 m.
- `mv_productionsumwd.txt` memakai definisi deepwater dari BOEM, jadi persentasenya tidak boleh dibandingkan langsung dengan kategori 200 m proyek.
- File BOEM yang dipakai **tidak punya koordinat**. File geospasial (batas lease) belum tersedia.

## 5. Data dan Lokasi File

- Data mentah tidak ada di GitHub; download dari Google Drive (link di README).
- **Salinan kanonik:** `data/raw/ais/` dan `data/raw/boem/`. Script juga membaca salinan di root dan membandingkan hash keduanya.
- Pada 27 Nov 2026, salinan root `mv_productiondata.txt` sempat rusak (ada karakter backtick di awal file akibat editor) dan sudah dipulihkan dari `data/raw/`. Pelajaran: data mentah dikunci dengan `chmod 444`; jangan pernah membuka lalu menyimpan file data di editor.
- Kolom AIS penting: `MMSI`, `BaseDateTime`, `LAT`/`LON` (cek nama persisnya), `SOG`, `COG`, `VesselType`, `dest_cluster`, `dist_km`, `ETA_hours`.

## 6. Tahap Berikutnya (urutan)

1. **Validasi KPI moving/stopped:** tetapkan satu ambang SOG untuk moving vs stopped, pastikan KPI1 dan KPI3 memakai populasi dan denominator yang sama (jumlahnya harus 100%), pastikan filter VesselType/Cluster konsisten antar-KPI, lalu hitung ulang dan dokumentasikan.
2. BAB III.1: penentuan grain dan proses bisnis (rekomendasi: satu observasi AIS kapal pada waktu tertentu).
3. BAB III.2–3.5: fact table, dimensi, diagram star schema, DDL.
4. BAB IV: ETL.
5. BAB V: Data Mining (pola aktivitas armada; **bukan** prediksi produksi, delay, cargo, atau BBM). Catatan: judul bab "prediktif", padahal kandidat metodenya (clustering) deskriptif. Diskusikan dengan tim.
6. BAB VI: Dashboard dan evaluasi KPI.

## 7. Open Issues

1. Definisi moving/stopped dan denominator KPI (101,77%).
2. Titik referensi `dist_km`.
3. Metode pembentukan `dest_cluster`.
4. Filter persis KPI 4 (19,91 jam vs 20,22 jam).
5. Satuan `MAX_WTR_DPTH`.
6. Ketersediaan file geospasial BOEM.
7. Arti VesselType 31 menurut dokumentasi sumber dataset.
