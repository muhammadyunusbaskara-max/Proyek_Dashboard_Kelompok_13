# Petunjuk Import Database (`classicmodels` & `chinook`)

Proyek **Database Analytics Dashboard — Kelompok 13** menggunakan dua basis data relasional pada **MySQL / MariaDB** (misalnya melalui **XAMPP**):
1. `classicmodels` (8 tabel) — file: `classicmodels.sql`
2. `chinook` (11 tabel) — file: `chinook.sql`

---

## Cara 1: Import via phpMyAdmin (XAMPP)

1. Buka **XAMPP Control Panel**, lalu klik **Start** pada layanan **Apache** dan **MySQL**.
2. Buka browser dan akses: `http://localhost/phpmyadmin`.
3. **Import Database `classicmodels`:**
   - Klik **New** di panel kiri → isi *Database name*: `classicmodels` → klik **Create**.
   - Pilih database `classicmodels` → klik tab **Import**.
   - Klik **Choose File** → pilih file `database/classicmodels.sql`.
   - Gulir ke bawah lalu klik **Import** / **Go**.
4. **Import Database `chinook`:**
   - Klik **New** di panel kiri → isi *Database name*: `chinook` → klik **Create**.
   - Pilih database `chinook` → klik tab **Import**.
   - Klik **Choose File** → pilih file `database/chinook.sql`.
   - Gulir ke bawah lalu klik **Import** / **Go**.

---

## Cara 2: Import via Terminal / MySQL CLI

Buka Command Prompt / Terminal di folder `database/`, lalu jalankan:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS classicmodels; CREATE DATABASE IF NOT EXISTS chinook;"
mysql -u root -p classicmodels < classicmodels.sql
mysql -u root -p chinook < chinook.sql
```

*(Jika MySQL XAMPP tidak menggunakan password, cukup tekan Enter saat diminta password atau hilangkan opsi `-p`.)*

---

## Verifikasi Hasil Import

Pastikan tabel telah berhasil terbentuk:
- **`classicmodels` (8 tabel):** `customers`, `employees`, `offices`, `orderdetails`, `orders`, `payments`, `productlines`, `products`.
- **`chinook` (11 tabel):** `album`, `artist`, `customer`, `employee`, `genre`, `invoice`, `invoiceline`, `mediatype`, `playlist`, `playlisttrack`, `track`.

Setelah kedua database berhasil di-import, sesuaikan kredensial koneksi pada file `source_code/.env` (mengacu pada `source_code/.env.example`).
