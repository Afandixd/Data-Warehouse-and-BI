# Offshore Logistics Performance Analysis
**Tugas Besar Data Warehouse & Business Intelligence (DWBI)**
Program Studi Sistem Informasi, Telkom University Surabaya, Semester 5

Proyek ini menganalisis aktivitas transportasi laut (pergerakan armada kapal) sebagai bagian dari sistem logistik offshore di Gulf of Mexico. Pendekatannya: Data Warehouse, ETL, Data Mining, dan dashboard Business Intelligence.

- **Sumber data utama:** AIS (Automatic Identification System), yaitu rekaman posisi dan kecepatan kapal pada 31 Maret 2022.
- **Data pendukung:** BOEM (Bureau of Ocean Energy Management), yaitu data produksi migas, kedalaman perairan, dan ringkasan produksi tahunan.

> **Sebelum mulai mengerjakan apa pun, baca:**
> 1. `docs/MASTER_CONTEXT.md` → acuan utama scope, KPI, dan aturan proyek
> 2. `AGENTS.md` → keputusan dan temuan terbaru (beberapa poin menggantikan isi master context)

---

## Status Pengerjaan

| Bagian | Status | Lokasi |
|---|---|---|
| BAB I – Objective, BSC, KPI | Draft selesai | – |
| BAB II – Sumber Data & EDA | **Final** (ada 4 catatan yang perlu dicek, lihat "Open Issues") | `reports/BAB_II_Final_Siap_Salin.docx` |
| Validasi KPI moving/stopped | **Berikutnya** | – |
| BAB III – Star Schema & DDL | Belum | – |
| BAB IV – ETL | Belum | – |
| BAB V – Data Mining | Belum | – |
| BAB VI – Dashboard & Evaluasi KPI | Belum | – |
| BAB VII – Pembagian Tugas | Belum | – |

---

## Struktur Folder

```
tubes/
├── AGENTS.md                 # brief untuk AI assistant (WAJIB dibaca)
├── README.md                 # file ini
├── requirements.txt          # daftar library Python
├── docs/
│   └── MASTER_CONTEXT.md     # acuan utama proyek
├── scripts/                  # script EDA (dan nanti ETL, data mining)
├── reports/
│   ├── figures/              # visualisasi EDA (PNG)
│   ├── *.md                  # laporan EDA per dataset
│   ├── *.json                # metrik EDA per dataset
│   └── *.csv                 # tabel ringkasan hasil EDA
├── notebooks/
├── database/                 # nanti: DDL dan skema Data Warehouse
├── dashboard/                # nanti: file dashboard BI
└── data/
    ├── raw/                  # TIDAK ada di GitHub → download dari Google Drive
    │   ├── ais/
    │   └── boem/
    └── processed/
```

---

## Setup untuk Anggota Tim

### 1. Clone repository
```bash
git clone https://github.com/Afandixd/Data-Warehouse-and-BI.git
cd Data-Warehouse-and-BI
```

### 2. Buat virtual environment dan install library
```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Download data dari Google Drive
Data mentah tidak disimpan di GitHub karena ukurannya besar (AIS ±230 MB).

**Link:** https://drive.google.com/drive/folders/1AtxQoePru2bwQXypxmljUH9K_CVO7TbJ?usp=sharing

Taruh hasil download persis seperti struktur ini:
```
data/raw/ais/processed_AIS_dataset.csv
data/raw/boem/mv_productiondata.txt
data/raw/boem/mv_production_waterdepth.txt
data/raw/boem/mv_productionsum.txt
data/raw/boem/mv_productionsumwd.txt
```

### 4. Salin data ke folder root
Script EDA membaca data dari **dua lokasi** (root dan `data/raw/`) dan membandingkan hash keduanya. Jadi salinan di root juga harus ada:
```bash
cp data/raw/ais/processed_AIS_dataset.csv data/raw/boem/*.txt .
```

### 5. Kunci data mentah (supaya tidak ter-edit tanpa sengaja)
```bash
chmod 444 data/raw/ais/* data/raw/boem/* processed_AIS_dataset.csv mv_*.txt
```

### 6. Tes setup
```bash
python scripts/eda_ais_eta_distribution.py
```
Kalau berhasil, akan muncul `capped_72h_pct : 72.51` (overall) dan `75.37` (cluster_2).

---

## Aturan Kerja Tim

1. **Data mentah tidak boleh diubah.** Semua transformasi menghasilkan file baru di `data/processed/`.
2. **Kerja di branch sendiri.** Jangan langsung di `main`:
   ```bash
   git pull origin main
   git checkout -b bab3-star-schema
   # ... kerja ...
   git add .
   git commit -m "BAB III: rancangan grain dan fact table"
   git push -u origin bab3-star-schema
   ```
   Setelah itu buat Pull Request di GitHub supaya bisa dicek sebelum digabung ke `main`.
3. **Selalu `git pull` sebelum mulai kerja.**
4. **Laporan Word yang dikerjakan bareng disimpan di Google Drive, bukan di Git.** Git tidak bisa menggabungkan perubahan file `.docx`. File Word di `reports/` hanya versi final sebagai acuan.
5. **Setiap script harus bisa dijalankan ulang** dan menghasilkan angka yang sama (reproducible).
6. **Angka di laporan harus berasal dari output script.** Jangan mengetik angka dari ingatan atau dari AI.

---

## Memakai AI Assistant (ChatGPT, Claude, Gemini, Antigravity, dll.)

Sebelum minta bantuan AI, **upload atau tempel dua file ini ke AI**:
1. `AGENTS.md`
2. `docs/MASTER_CONTEXT.md`

Contoh prompt pembuka:
```
Aku anggota tim proyek DWBI "Offshore Logistics Performance Analysis".
Baca AGENTS.md dan MASTER_CONTEXT.md yang aku lampirkan.
Kalau ada yang bertentangan, AGENTS.md yang berlaku (lebih baru).
Tugasku sekarang: [contoh: merancang grain dan fact table untuk BAB III.1].
Jangan kerjakan semua tahap sekaligus. Beri checkpoint untuk aku validasi.
```

Antigravity bisa membaca `AGENTS.md` langsung dari folder proyek. Tetap sebutkan di prompt agar AI membacanya.

---

## Open Issues (belum terjawab)

| No | Masalah | Dampak |
|---|---|---|
| 1 | KPI 1 (24,10%) + KPI 3 (77,67%) = 101,77% → definisi moving/stopped atau denominatornya tidak konsisten | KPI belum boleh dipakai sebagai angka final |
| 2 | Titik referensi `dist_km` belum diketahui (destinasi kapal atau pusat `dest_cluster`) | Interpretasi KPI 5 |
| 3 | Metode pembentukan `dest_cluster` belum didokumentasikan | Penjelasan area analisis |
| 4 | Filter persis yang menghasilkan median ETA 19,91 jam (KPI 4) belum diketahui | Validasi KPI 4 |
| 5 | Satuan `MAX_WTR_DPTH` dicurigai (maksimum 3.402 "ft" terlalu dangkal untuk deepwater GoM) | Kategori kedalaman |
| 6 | Belum ada file geospasial BOEM (batas lease) | Integrasi spasial AIS–BOEM |
| 7 | Arti VesselType 31 belum dikonfirmasi dari dokumentasi sumber (standar AIS: 31 = towing) | Label KPI 6 |
