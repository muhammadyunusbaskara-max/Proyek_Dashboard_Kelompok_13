import os
import sys
import pandas as pd
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from ui_style import inject_custom_css, render_hero, render_sidebar_info

st.set_page_config(page_title="Tentang Proyek - Kelompok 13", page_icon="ℹ️", layout="wide")

inject_custom_css()
render_sidebar_info("Tentang Proyek")

render_hero(
    badge="Dokumentasi Sistem & Identitas Pengembang",
    title="ℹ️ Tentang Proyek",
    subtitle="Identitas akademik Kelompok 13, arsitektur teknologi, serta dokumentasi skema dan sumber basis data Classicmodels dan Chinook.",
)

col1, col2 = st.columns(2, gap="large")

with col1:
    with st.container(border=True):
        st.subheader("🏫 Identitas Akademik & Tim")
        st.markdown(
            """
            **Judul Proyek:**  
            Proyek Pengembangan Aplikasi dan Analisis Data *Classicmodels* dan *Chinook*

            **Mata Kuliah:** Basis Data untuk Statistika  
            **Program Studi:** Statistika  
            **Departemen:** Pendidikan Matematika, FMIPA  
            **Institusi:** Universitas Negeri Yogyakarta (2026)

            **Anggota Kelompok 13:**
            1. **Muhammad Yunus Baskara** — `25031030031`
            2. **Dwi Anggi Saputri** — `25031030040`
            3. **Marsya Candra Dinata** — `25031030045`
            4. **Shofiyah Nurul Ashfiyah** — `25031030100`
            """
        )

with col2:
    with st.container(border=True):
        st.subheader("🛠️ Teknologi & Pustaka (Tech Stack)")
        st.markdown(
            """
            * **MySQL / MariaDB (XAMPP):** Server basis data relasional tempat penyimpanan skema `classicmodels` (8 tabel) dan `chinook` (11 tabel).
            * **DBeaver:** Perancangan dan visualisasi *Entity Relationship Diagram* (ERD) dengan notasi *Crow's Foot*.
            * **SQLAlchemy & PyMySQL:** Penghubung (*database connector*) antara basis data MySQL dan skrip Python.
            * **Python-dotenv:** Pengelolaan konfigurasi kredensial koneksi secara aman dan terpisah melalui berkas `.env`.
            * **Pandas:** Pengolahan, pembersihan, agregasi, dan pemfilteran data hasil eksekusi kueri SQL.
            * **Plotly & Streamlit:** Pembuatan grafik analitik interaktif, peta choropleth, dan antarmuka *dashboard* berbasis web.
            """
        )

st.markdown('<div class="section-header">🗄️ Dokumentasi Sumber & Struktur Basis Data</div>', unsafe_allow_html=True)

tab_cm, tab_ch, tab_arch = st.tabs([
    "🚗 Skema Classicmodels (8 Tabel)",
    "🎵 Skema Chinook (11 Tabel)",
    "⚙️ Alur Pipeline Data",
])

with tab_cm:
    st.markdown(
        "**Sumber Basis Data:** MySQL Tutorial Official Sample Database (`classicmodels`) — "
        "Merepresentasikan operasional penjualan grosir (B2B) model replika kendaraan klasik."
    )
    df_cm_schema = pd.DataFrame(
        [
            ("productlines", "productLine", "-", "Master kategori lini produk miniatur kendaraan"),
            ("products", "productCode", "productLine", "Katalog produk, stok (quantityInStock), buyPrice, MSRP"),
            ("offices", "officeCode", "-", "Lokasi, alamat, dan wilayah kantor cabang"),
            ("employees", "employeeNumber", "officeCode, reportsTo", "Profil tenaga penjual dan hierarki pelaporan"),
            ("customers", "customerNumber", "salesRepEmployeeNumber", "Profil pelanggan, negara, dan batas kredit"),
            ("orders", "orderNumber", "customerNumber", "Header transaksi, tanggal pesan/kirim, dan status"),
            ("orderdetails", "orderNumber, productCode", "orderNumber, productCode", "Rincian item produk, kuantitas, dan harga satuan"),
            ("payments", "customerNumber, checkNumber", "customerNumber", "Riwayat pelunasan pembayaran pelanggan"),
        ],
        columns=["Nama Tabel", "Primary Key (PK)", "Foreign Key (FK)", "Fungsi Utama"],
    )
    st.dataframe(df_cm_schema, use_container_width=True, hide_index=True)

with tab_ch:
    st.markdown(
        "**Sumber Basis Data:** Official Chinook Database Repository (`chinook`, versi MySQL) — "
        "Merepresentasikan operasional toko ritel media musik digital."
    )
    df_ch_schema = pd.DataFrame(
        [
            ("artist", "ArtistId", "-", "Master daftar artis atau grup musik"),
            ("album", "AlbumId", "ArtistId", "Daftar album musik milik masing-masing artis"),
            ("mediatype", "MediaTypeId", "-", "Master format berkas digital (MPEG, AAC, dll.)"),
            ("genre", "GenreId", "-", "Master klasifikasi aliran musik (Rock, Jazz, Latin, dll.)"),
            ("track", "TrackId", "AlbumId, MediaTypeId, GenreId", "Katalog trek lagu, durasi (ms), ukuran, dan harga"),
            ("playlist", "PlaylistId", "-", "Daftar nama playlist musik"),
            ("playlisttrack", "PlaylistId, TrackId", "PlaylistId, TrackId", "Tabel relasi many-to-many playlist dan trek"),
            ("employee", "EmployeeId", "ReportsTo", "Profil staf pendukung dan struktur atasan"),
            ("customer", "CustomerId", "SupportRepId", "Profil pelanggan dan staf pendukung"),
            ("invoice", "InvoiceId", "CustomerId", "Header faktur pembelian, tanggal, dan negara tagihan"),
            ("invoiceline", "InvoiceLineId", "InvoiceId, TrackId", "Rincian item trek lagu, harga satuan, dan kuantitas"),
        ],
        columns=["Nama Tabel", "Primary Key (PK)", "Foreign Key (FK)", "Fungsi Utama"],
    )
    st.dataframe(df_ch_schema, use_container_width=True, hide_index=True)

with tab_arch:
    st.markdown(
        """
        **Alur Kerja Sistem (*End-to-End Analytics Pipeline*):**
        1. **Lapisan Penyimpanan (MySQL/MariaDB via XAMPP):** Menyimpan tabel normalisasi `classicmodels` dan `chinook`.
        2. **Lapisan Koneksi & Kueri (`db_connection.py` + `queries/`):** Menjalankan kueri SQL terstruktur (*JOIN*, agregasi, dan kalkulasi metrik) melalui `SQLAlchemy` dan `PyMySQL` dengan kredensial aman dari `.env`.
        3. **Lapisan Caching & Transformasi (`Pandas` + `@st.cache_data`):** Mempercepat respons filter dinamis dan menghitung KPI secara *real-time*.
        4. **Lapisan Presentasi (`Streamlit` + `Plotly`):** Menyajikan kartu KPI, grafik interaktif, peta *choropleth*, tabel eksplorasi SQL, *auto-insight* dinamis, serta fitur unduh CSV.
        """
    )