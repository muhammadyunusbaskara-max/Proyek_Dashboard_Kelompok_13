import streamlit as st
from ui_style import inject_custom_css, render_hero, render_sidebar_info

st.set_page_config(
    page_title="Database Analytics Dashboard - Kelompok 13",
    page_icon="📊",
    layout="wide",
)

inject_custom_css()
render_sidebar_info("Overview (Halaman Utama)")

render_hero(
    badge="Proyek Akhir • Basis Data untuk Statistika • FMIPA UNY 2026",
    title="📊 Database Analytics Dashboard",
    subtitle=(
        "Platform analitik dan visualisasi data interaktif berbasis SQL, Plotly, dan Streamlit "
        "untuk mengeksplorasi skema basis data relasional Classicmodels dan Chinook."
    ),
)

# Ringkasan Statistik Arsitektur Proyek
s1, s2, s3, s4 = st.columns(4)
s1.metric("Basis Data Relasional", "2 Skema", "B2B & Digital Retail")
s2.metric("Total Tabel Terintegrasi", "19 Tabel", "8 Classicmodels + 11 Chinook")
s3.metric("Kueri Analitik SQL", "20+ Kueri", "JOIN, Agregasi & Subquery")
s4.metric("KPI & Visualisasi", "11 KPI | 13+ Grafik", "Filter Dinamis & Ekspor CSV")

st.markdown('<div class="section-header">🗂️ Pilih Modul Dashboard Analitik</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")

with col1:
    with st.container(border=True):
        st.subheader("🚗 Database 1: Classicmodels")
        st.caption("Penjualan Grosir (B2B) Model Replika Kendaraan Klasik")
        st.markdown(
            """
            * **Struktur Skema:** 8 tabel saling berelasi (`productlines`, `products`, `offices`, `employees`, `customers`, `orders`, `orderdetails`, `payments`).
            * **5 KPI Utama:** Total Penjualan, Realisasi Pembayaran, Jumlah Pesanan, Pelanggan Aktif, dan Nilai Stok Inventaris.
            * **Fokus Analisis:** Tren penjualan, margin laba kotor per lini produk, sebaran pasar geografis, ketepatan waktu pengiriman, status pesanan, kinerja *sales representative*, serta valuasi stok.
            """
        )
        if st.button("Buka Dashboard Classicmodels →", type="primary", use_container_width=True):
            st.switch_page("pages/1_Dashboard_Classicmodels.py")

with col2:
    with st.container(border=True):
        st.subheader("🎵 Database 2: Chinook")
        st.caption("Toko Ritel Media Musik Digital (Digital Media Store)")
        st.markdown(
            """
            * **Struktur Skema:** 11 tabel saling berelasi (`artist`, `album`, `track`, `genre`, `mediatype`, `playlist`, `playlisttrack`, `employee`, `customer`, `invoice`, `invoiceline`).
            * **6 KPI Utama:** Total Pendapatan, Total Trek Terjual, Jumlah Faktur, Jumlah Pelanggan, Rata-rata Nilai Transaksi, dan Rata-rata Durasi Trek.
            * **Fokus Analisis:** Tren pendapatan & frekuensi faktur, preferensi *genre*, artis & album terpopuler, sebaran geografis, format media digital, serta karakteristik durasi trek.
            """
        )
        if st.button("Buka Dashboard Chinook →", type="primary", use_container_width=True):
            st.switch_page("pages/2_Dashboard_Chinook.py")

st.markdown("")

c_goal, c_team = st.columns([1.4, 1], gap="large")

with c_goal:
    with st.container(border=True):
        st.subheader("🎯 Tujuan Proyek")
        st.markdown(
            """
            1. Memahami struktur, atribut, dan relasi antartabel (*primary key* dan *foreign key*) pada basis data **Classicmodels** dan **Chinook** dalam bentuk *Entity Relationship Diagram* (ERD) notasi *Crow's Foot*.
            2. Menyusun dan mengimplementasikan **minimal 10 kueri SQL** per basis data untuk mengekstraksi dan mengagregasi informasi analitik.
            3. Merancang indikator kinerja utama (**KPI**) yang sesuai: kinerja penjualan, pembayaran, dan stok pada *Classicmodels*, serta pendapatan dan preferensi produk musik pada *Chinook*.
            4. Membangun visualisasi data interaktif menggunakan **Plotly** dan **Streamlit** yang dilengkapi filter dinamis, kontrol *Top-N*, tampilan peta, serta fitur ekspor data.
            5. Menginterpretasikan hasil visualisasi menjadi temuan (*insight*) otomatis yang didukung oleh data.
            """
        )

with c_team:
    with st.container(border=True):
        st.subheader("👥 Tim Pengembang (Kelompok 13)")
        st.markdown(
            """
            | Nama Mahasiswa | NIM |
            | :--- | :--- |
            | **Muhammad Yunus Baskara** | `25031030031` |
            | **Dwi Anggi Saputri** | `25031030040` |
            | **Marsya Candra Dinata** | `25031030045` |
            | **Shofiyah Nurul Ashfiyah** | `25031030100` |

            **Mata Kuliah:** Basis Data untuk Statistika  
            **Program Studi:** Statistika, Departemen Pendidikan Matematika  
            **Institusi:** FMIPA, Universitas Negeri Yogyakarta (2026)
            """
        )
        if st.button("Lihat Informasi Lengkap & Arsitektur →", use_container_width=True):
            st.switch_page("pages/3_Tentang.py")