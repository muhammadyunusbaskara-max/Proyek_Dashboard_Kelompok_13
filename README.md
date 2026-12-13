# 📊 Database Analytics Dashboard — Kelompok 13

Proyek Akhir Mata Kuliah **Basis Data untuk Statistika**  
Program Studi Statistika, Departemen Pendidikan Matematika, FMIPA Universitas Negeri Yogyakarta (2026)

## 👥 Tim Pengembang (Kelompok 13)

| Nama Mahasiswa | NIM |
| :--- | :--- |
| Muhammad Yunus Baskara | `25031030031` |
| Dwi Anggi Saputri | `25031030040` |
| Marsya Candra Dinata | `25031030045` |
| Shofiyah Nurul Ashfiyah | `25031030100` |

---

## 📌 Deskripsi Proyek

Platform analitik dan visualisasi data interaktif berbasis **Python, SQL (MySQL), Plotly, dan Streamlit** untuk mengeksplorasi dua skema basis data relasional:

1. **Classicmodels** (8 tabel): Analisis penjualan grosir (B2B) model replika kendaraan klasik — mencakup tren penjualan, margin laba kotor per lini produk, sebaran pasar geografis, ketepatan pengiriman, status pesanan, kinerja *sales representative*, dan valuasi stok.
2. **Chinook** (11 tabel): Analisis toko ritel media musik digital — mencakup tren pendapatan, preferensi *genre*, artis & album terpopuler, sebaran geografis pelanggan, format media digital, dan karakteristik durasi trek.

---

## 🗂️ Struktur Folder

```text
.
├── README.md
├── run_dashboard.bat
└── CLASSICMODELS_PROJECT UAS BDS - Copy (2)/
    ├── database/
    │   ├── classicmodels.sql
    │   └── chinook.sql
    ├── dokumentasi/
    └── source_code/
        ├── .streamlit/
        │   └── config.toml
        ├── pages/
        │   ├── 1_Dashboard_Classicmodels.py
        │   ├── 2_Dashboard_Chinook.py
        │   └── 3_Tentang.py
        ├── queries/
        │   ├── classicmodels_queries.py
        │   └── chinook_queries.py
        ├── .env
        ├── .env.example
        ├── app.py
        ├── db_connection.py
        ├── README.md
        ├── requirements.txt
        └── ui_style.py
```

---

## ⚙️ Prasyarat

Sebelum menjalankan aplikasi, pastikan perangkat sudah terpasang:

1. **Python 3.10+** (pastikan opsi *Add Python to PATH* aktif saat instalasi)
2. **MySQL Server** (misalnya melalui **XAMPP**, Laragon, atau MySQL Workbench)

---

## 🚀 Cara Instalasi & Menjalankan Aplikasi

### 1. Import Basis Data ke MySQL
1. Jalankan layanan **MySQL** (misalnya klik *Start* pada MySQL di XAMPP Control Panel).
2. Buat dua database di phpMyAdmin / MySQL dengan nama:
   - `classicmodels`
   - `chinook`
3. Import file SQL yang tersedia di folder `database/`:
   - `database/classicmodels.sql` → ke database `classicmodels`
   - `database/chinook.sql` → ke database `chinook`

### 2. Konfigurasi Koneksi Database (`.env`)
Buka file `source_code/.env` (atau salin dari `source_code/.env.example`) dan sesuaikan dengan konfigurasi MySQL lokal Anda:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_CLASSICMODELS=classicmodels
DB_CHINOOK=chinook
```

### 3. Wajib Install Library Python (Pengganti Folder `venv`)
Folder `venv` sengaja tidak disertakan agar ukuran arsip ringan dan portabel lintas perangkat. **Sebelum menjalankan `run_dashboard.bat` atau `streamlit run app.py`, wajib meng-install seluruh library dari `requirements.txt` terlebih dahulu.**

Buka Terminal / Command Prompt di folder utama proyek (lokasi file `run_dashboard.bat`), lalu pilih salah satu cara berikut:

- **Cara A (Langsung ke Python Utama — Paling Mudah):**
  ```bash
  python -m pip install -r "CLASSICMODELS_PROJECT UAS BDS - Copy (2)\source_code\requirements.txt"
  ```
- **Cara B (Menggunakan Virtual Environment `.venv` — Disarankan):**
  ```bash
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r "CLASSICMODELS_PROJECT UAS BDS - Copy (2)\source_code\requirements.txt"
  ```

Daftar library yang dibutuhkan (`requirements.txt`):
- `streamlit>=1.32.0`
- `sqlalchemy>=2.0.0`
- `pymysql>=1.1.0`
- `pandas>=2.0.0`
- `plotly>=5.18.0`
- `python-dotenv>=1.0.0`

### 4. Jalankan Dashboard
Setelah seluruh library di langkah 3 selesai terpasang, jalankan aplikasi dengan salah satu cara berikut:

- **Cara 1 (Cepat - Windows):** Klik 2x file `run_dashboard.bat`.
- **Cara 2 (Manual via Terminal):**
  ```bash
  cd "CLASSICMODELS_PROJECT UAS BDS - Copy (2)\source_code"
  python -m streamlit run app.py
  ```

Dashboard akan otomatis terbuka di browser pada alamat default: `http://localhost:8501`.

---

## 🛠️ Troubleshooting (`ModuleNotFoundError`)

Jika saat membuka halaman dashboard muncul error seperti:
- `ModuleNotFoundError: No module named 'plotly'`
- `ModuleNotFoundError: No module named 'dotenv'`
- `ModuleNotFoundError: No module named 'sqlalchemy'` / `'pymysql'` / `'pandas'`

Artinya library tersebut belum terpasang pada interpreter Python yang digunakan untuk menjalankan Streamlit. Jalankan perintah berikut di Terminal / Command Prompt dari folder utama proyek, lalu tutup dan jalankan ulang `run_dashboard.bat`:

```bash
python -m pip install -r "CLASSICMODELS_PROJECT UAS BDS - Copy (2)\source_code\requirements.txt"
```

Atau install langsung secara manual:

```bash
pip install plotly
pip install python-dotenv
```

Atau install semua library sekaligus:

```bash
python -m pip install streamlit sqlalchemy pymysql pandas plotly python-dotenv
```
