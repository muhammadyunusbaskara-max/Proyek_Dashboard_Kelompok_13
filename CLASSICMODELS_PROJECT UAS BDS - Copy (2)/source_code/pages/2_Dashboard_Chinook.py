import os
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from db_connection import run_query
from queries import chinook_queries as chq
from ui_style import COLOR_PALETTE, inject_custom_css, render_hero, render_sidebar_info, style_plotly_fig

st.set_page_config(page_title="Dashboard Chinook", page_icon="🎵", layout="wide")

inject_custom_css()
render_sidebar_info("Dashboard Chinook")

render_hero(
    badge="Database 2 • Toko Ritel Media Musik Digital",
    title="🎵 Dashboard Analitik Chinook",
    subtitle="Analisis tren pendapatan transaksi musik digital, volume trek terjual, preferensi genre, artis & album terpopuler, format media, serta karakteristik durasi lagu.",
)


@st.cache_data(ttl=300)
def load_chinook_data():
    df_base = run_query("DB_CHINOOK", chq.Q1_BASE_SALES)
    df_genre_dur = run_query("DB_CHINOOK", chq.Q4_GENRE_SALES_DURATION)
    df_top_artist = run_query("DB_CHINOOK", chq.Q5_TOP_ARTISTS)
    df_top_album = run_query("DB_CHINOOK", chq.Q6_TOP_ALBUMS)
    df_top_cust = run_query("DB_CHINOOK", chq.Q8_TOP_CUSTOMERS)
    df_media_pref = run_query("DB_CHINOOK", chq.Q9_MEDIATYPE_PREFERENCE)
    return df_base, df_genre_dur, df_top_artist, df_top_album, df_top_cust, df_media_pref


try:
    df, df_genre_dur, df_top_artist, df_top_album, df_top_cust, df_media_pref = load_chinook_data()
except Exception as e:
    st.error(
        f"Gagal terhubung ke database Chinook. Pastikan XAMPP MySQL aktif dan file .env sudah sesuai. Detail: {e}"
    )
    st.stop()

all_years = sorted(df["invoiceYear"].dropna().unique().tolist())
all_genres = sorted(df["genreName"].dropna().unique().tolist())
all_media = sorted(df["mediaTypeName"].dropna().unique().tolist())
all_countries = sorted(df["BillingCountry"].dropna().unique().tolist())

if "ch_years" not in st.session_state:
    st.session_state.ch_years = all_years
if "ch_genres" not in st.session_state:
    st.session_state.ch_genres = all_genres
if "ch_media" not in st.session_state:
    st.session_state.ch_media = all_media
if "ch_countries" not in st.session_state:
    st.session_state.ch_countries = all_countries


def reset_ch_filters():
    st.session_state.ch_years = all_years
    st.session_state.ch_genres = all_genres
    st.session_state.ch_media = all_media
    st.session_state.ch_countries = all_countries


# Panel Filter Interaktif
with st.container(border=True):
    st.markdown("**🎛️ Panel Filter Dinamis**")
    f1, f2, f3, f4, f_btn = st.columns([0.95, 1.35, 1.25, 1.25, 0.75])
    with f1:
        sel_years = st.multiselect("Tahun Transaksi", all_years, key="ch_years")
    with f2:
        sel_genres = st.multiselect("Aliran Musik (Genre)", all_genres, key="ch_genres")
    with f3:
        sel_media = st.multiselect("Jenis Media", all_media, key="ch_media")
    with f4:
        sel_countries = st.multiselect("Negara Penagihan", all_countries, key="ch_countries")
    with f_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        st.button("🔄 Reset", on_click=reset_ch_filters, use_container_width=True)

df_filtered = df[
    (df["invoiceYear"].isin(sel_years))
    & (df["genreName"].isin(sel_genres))
    & (df["mediaTypeName"].isin(sel_media))
    & (df["BillingCountry"].isin(sel_countries))
]

if df_filtered.empty:
    st.warning(
        "Tidak ada data yang sesuai dengan kombinasi filter yang dipilih. Klik tombol **🔄 Reset** untuk menampilkan seluruh data."
    )
    st.stop()

# Status Strip & Export Data Terfilter
st_info, st_dl = st.columns([3.5, 1])
with st_info:
    st.markdown(
        f"""
        <div class="status-strip">
            📌 Menampilkan <b>{len(df_filtered):,}</b> dari <b>{len(df):,}</b> baris item faktur
            &nbsp;|&nbsp; Periode aktif: <b>{min(sel_years)}–{max(sel_years)}</b>
            &nbsp;|&nbsp; Genre: <b>{len(sel_genres)}/{len(all_genres)}</b>
            &nbsp;|&nbsp; Negara: <b>{len(sel_countries)}/{len(all_countries)}</b>
        </div>
        """,
        unsafe_allow_html=True,
    )
with st_dl:
    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
    st.download_button(
        label="⬇️ Unduh Data Terfilter (CSV)",
        data=df_filtered.to_csv(index=False).encode("utf-8"),
        file_name="chinook_filtered.csv",
        mime="text/csv",
        use_container_width=True,
    )

# 6 Kartu KPI (5 KPI Laporan Bab 2.4.2 + 1 KPI Durasi Trek dari UI awal)
total_revenue = df_filtered["sales"].sum()
total_tracks_sold = int(df_filtered["Quantity"].sum())
total_invoices = df_filtered["InvoiceId"].nunique()
total_customers = df_filtered["CustomerId"].nunique()
avg_invoice_val = (total_revenue / total_invoices) if total_invoices > 0 else 0
avg_duration = df_filtered["durationMinutes"].mean()

r1k1, r1k2, r1k3 = st.columns(3)
r1k1.metric("Total Pendapatan", f"${total_revenue:,.2f}", f"Dari {df_filtered['BillingCountry'].nunique()} negara")
r1k2.metric("Total Trek Terjual", f"{total_tracks_sold:,} Trek", f"{df_filtered['genreName'].nunique()} genre aktif")
r1k3.metric("Jumlah Transaksi (Faktur)", f"{total_invoices:,}", "Faktur unik tercatat")

r2k1, r2k2, r2k3 = st.columns(3)
r2k1.metric("Jumlah Pelanggan", f"{total_customers:,}", "Pelanggan aktif bertransaksi")
r2k2.metric("Rata-rata Nilai Transaksi", f"${avg_invoice_val:,.2f}", "Pendapatan per faktur")
r2k3.metric("Rata-rata Durasi Trek", f"{avg_duration:.2f} Menit", "Rata-rata durasi item terjual")

# Kontrol Interaksi Visualisasi
with st.expander("⚙️ Pengaturan Interaktivitas Grafik (Top-N, Metrik Tren, Katalog & Peta)", expanded=True):
    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.1, 1.3, 1.3, 1.3])
    with ctrl1:
        top_n = st.slider("Peringkat (Top-N)", min_value=5, max_value=15, value=10, step=1, key="ch_topn")
    with ctrl2:
        trend_opt = st.radio(
            "Metrik Tren Waktu",
            ["Pendapatan (USD)", "Frekuensi Faktur"],
            horizontal=True,
            key="ch_trend_opt",
        )
    with ctrl3:
        geo_opt = st.radio(
            "Tampilan Negara",
            ["Bar Pendapatan", "Bar Pelanggan", "Peta Dunia"],
            horizontal=True,
            key="ch_geo_opt",
        )
    with ctrl4:
        catalog_opt = st.radio(
            "Peringkat Katalog",
            ["Top Artis", "Top Album (SQL)"],
            horizontal=True,
            key="ch_cat_opt",
        )

# Agregasi Data Grafik
if trend_opt == "Pendapatan (USD)":
    trend = df_filtered.groupby("invoiceMonth", as_index=False)["sales"].sum().sort_values("invoiceMonth")
    t_col, t_lbl, t_fmt = "sales", "Pendapatan (USD)", "$%{y:,.2f}"
else:
    trend = df_filtered.groupby("invoiceMonth", as_index=False)["InvoiceId"].nunique().sort_values("invoiceMonth")
    t_col, t_lbl, t_fmt = "InvoiceId", "Jumlah Faktur", "%{y:,} faktur"

by_genre = (
    df_filtered.groupby("genreName", as_index=False)
    .agg(sales=("sales", "sum"), qty=("Quantity", "sum"))
    .sort_values("sales", ascending=False)
    .head(top_n)
    .sort_values("sales", ascending=True)
)

by_country_all = (
    df_filtered.groupby("BillingCountry", as_index=False)
    .agg(sales=("sales", "sum"), customers=("CustomerId", "nunique"), invoices=("InvoiceId", "nunique"))
    .sort_values("sales", ascending=False)
)

by_artist = (
    df_filtered.groupby("artistName", as_index=False)
    .agg(sales=("sales", "sum"), qty=("Quantity", "sum"))
    .sort_values("sales", ascending=False)
    .head(top_n)
    .sort_values("sales", ascending=True)
)

by_media = (
    df_filtered.groupby("mediaTypeName", as_index=False)
    .agg(Quantity=("Quantity", "sum"), sales=("sales", "sum"))
    .sort_values("Quantity", ascending=False)
)

dur_genre = (
    df_filtered.groupby("genreName", as_index=False)["durationMinutes"]
    .mean()
    .sort_values("durationMinutes", ascending=False)
    .head(top_n)
    .sort_values("durationMinutes", ascending=True)
)

tab_all, tab_sql = st.tabs(["📈 Visualisasi Analitik & Insight", "📋 Tabel Hasil Analisis SQL & Ekspor"])

with tab_all:
    # Baris 1: Tren & Genre
    c1, c2 = st.columns([1.2, 1], gap="medium")
    with c1:
        with st.container(border=True):
            fig_trend = px.area(
                trend,
                x="invoiceMonth",
                y=t_col,
                markers=True,
                title=f"Tren {trend_opt} Musik Digital per Bulan",
                labels={"invoiceMonth": "Periode (Bulan)", t_col: t_lbl},
            )
            fig_trend.update_traces(
                line=dict(color="#0D9488", width=2.5),
                fillcolor="rgba(13, 148, 136, 0.14)",
                hovertemplate=f"<b>%{{x}}</b><br>{t_lbl}: {t_fmt}<extra></extra>",
            )
            st.plotly_chart(style_plotly_fig(fig_trend, height=370), use_container_width=True)

    with c2:
        with st.container(border=True):
            fig_genre = px.bar(
                by_genre,
                x="sales",
                y="genreName",
                orientation="h",
                color="qty",
                color_continuous_scale="Blues",
                custom_data=["qty"],
                title=f"Top {top_n} Genre Paling Diminati",
                labels={"sales": "Pendapatan (USD)", "genreName": "", "qty": "Trek Terjual"},
            )
            fig_genre.update_traces(
                hovertemplate="<b>%{y}</b><br>Pendapatan: $%{x:,.2f}<br>Trek Terjual: %{customdata[0]:,}<extra></extra>"
            )
            st.plotly_chart(style_plotly_fig(fig_genre, height=370), use_container_width=True)

    # Baris 2: Negara & Artis/Album
    c3, c4 = st.columns(2, gap="medium")
    with c3:
        with st.container(border=True):
            if geo_opt == "Bar Pendapatan":
                fig_country = px.bar(
                    by_country_all.head(top_n),
                    x="BillingCountry",
                    y="sales",
                    color="sales",
                    color_continuous_scale="Blues",
                    custom_data=["customers", "invoices"],
                    title=f"Top {top_n} Negara Penyumbang Pendapatan",
                    labels={"BillingCountry": "Negara", "sales": "Pendapatan (USD)"},
                )
                fig_country.update_traces(
                    hovertemplate=(
                        "<b>%{x}</b><br>Pendapatan: $%{y:,.2f}<br>"
                        "Pelanggan: %{customdata[0]:,}<br>Faktur: %{customdata[1]:,}<extra></extra>"
                    )
                )
                fig_country.update_coloraxes(showscale=False)
                st.plotly_chart(style_plotly_fig(fig_country, height=370), use_container_width=True)
            elif geo_opt == "Bar Pelanggan":
                top_cust_ctry = by_country_all.sort_values("customers", ascending=False).head(top_n)
                fig_country = px.bar(
                    top_cust_ctry,
                    x="BillingCountry",
                    y="customers",
                    color="customers",
                    color_continuous_scale="Teal",
                    custom_data=["sales", "invoices"],
                    title=f"Top {top_n} Sebaran Pelanggan per Negara Penagihan",
                    labels={"BillingCountry": "Negara", "customers": "Jumlah Pelanggan"},
                )
                fig_country.update_traces(
                    hovertemplate=(
                        "<b>%{x}</b><br>Pelanggan: %{y:,}<br>"
                        "Pendapatan: $%{customdata[0]:,.2f}<br>Faktur: %{customdata[1]:,}<extra></extra>"
                    )
                )
                fig_country.update_coloraxes(showscale=False)
                st.plotly_chart(style_plotly_fig(fig_country, height=370), use_container_width=True)
            else:
                fig_map = px.choropleth(
                    by_country_all,
                    locations="BillingCountry",
                    locationmode="country names",
                    color="sales",
                    hover_name="BillingCountry",
                    hover_data={"sales": ":$,.2f", "customers": True, "invoices": True, "BillingCountry": False},
                    color_continuous_scale="Teal",
                    title="Sebaran Global Pendapatan Toko Musik Digital",
                )
                fig_map.update_geos(showframe=False, showcoastlines=True, coastlinecolor="#CBD5E1")
                st.plotly_chart(style_plotly_fig(fig_map, height=370), use_container_width=True)

    with c4:
        with st.container(border=True):
            if catalog_opt == "Top Artis":
                fig_artist = px.bar(
                    by_artist,
                    x="sales",
                    y="artistName",
                    orientation="h",
                    color="sales",
                    color_continuous_scale="Indigo" if hasattr(px.colors.sequential, "Indigo") else "Blues",
                    custom_data=["qty"],
                    title=f"Top {top_n} Artis Berdasarkan Pendapatan",
                    labels={"sales": "Pendapatan (USD)", "artistName": ""},
                )
                fig_artist.update_traces(
                    hovertemplate="<b>%{y}</b><br>Pendapatan: $%{x:,.2f}<br>Trek Terjual: %{customdata[0]:,}<extra></extra>"
                )
                fig_artist.update_coloraxes(showscale=False)
                st.plotly_chart(style_plotly_fig(fig_artist, height=370), use_container_width=True)
            else:
                # Deteksi kolom album & metrik numerik secara aman dari hasil Query 6
                text_cols = df_top_album.select_dtypes(include=["object", "string"]).columns.tolist()
                num_cols = df_top_album.select_dtypes(include=["number"]).columns.tolist()
                if text_cols and num_cols:
                    lbl_col = text_cols[0]
                    val_col = num_cols[-1]
                    alb_plot = df_top_album.head(top_n).sort_values(val_col, ascending=True)
                    fig_alb = px.bar(
                        alb_plot,
                        x=val_col,
                        y=lbl_col,
                        orientation="h",
                        color=val_col,
                        color_continuous_scale="Teal",
                        title=f"Top {min(top_n, len(alb_plot))} Album Terlaris (Hasil Query 6)",
                        labels={val_col: val_col.replace("_", " ").title(), lbl_col: ""},
                    )
                    fig_alb.update_coloraxes(showscale=False)
                    st.plotly_chart(style_plotly_fig(fig_alb, height=370), use_container_width=True)
                else:
                    st.dataframe(df_top_album, use_container_width=True)

    # Baris 3: Proporsi Format Media & Durasi Terpanjang
    c5, c6 = st.columns([0.95, 1.25], gap="medium")
    with c5:
        with st.container(border=True):
            fig_media = px.pie(
                by_media,
                names="mediaTypeName",
                values="Quantity",
                hole=0.52,
                color_discrete_sequence=COLOR_PALETTE,
                title="Proporsi Preferensi Format Media Digital",
                labels={"mediaTypeName": "Jenis Media", "Quantity": "Trek Terjual"},
            )
            fig_media.update_traces(textposition="inside", textinfo="percent")
            st.plotly_chart(style_plotly_fig(fig_media, height=370, show_legend=True), use_container_width=True)

    with c6:
        with st.container(border=True):
            fig_dur = px.bar(
                dur_genre,
                x="durationMinutes",
                y="genreName",
                orientation="h",
                color="durationMinutes",
                color_continuous_scale="Teal",
                title=f"Top {top_n} Genre dengan Rata-rata Durasi Terpanjang",
                labels={"durationMinutes": "Rata-rata Durasi (Menit)", "genreName": ""},
            )
            fig_dur.update_traces(
                hovertemplate="<b>%{y}</b><br>Rata-rata Durasi: %{x:.2f} menit<extra></extra>"
            )
            fig_dur.update_coloraxes(showscale=False)
            st.plotly_chart(style_plotly_fig(fig_dur, height=370), use_container_width=True)

    # Baris 4: Insight Dinamis
    st.markdown('<div class="section-header">💡 Insight Utama (Dinamis Sesuai Filter)</div>', unsafe_allow_html=True)

    top_genre_row = by_genre.iloc[-1]
    top_genre_share = (top_genre_row["sales"] / total_revenue * 100) if total_revenue > 0 else 0
    runner_genres = by_genre.iloc[:-1].tail(2)["genreName"].tolist()[::-1]
    runner_text = f", diikuti oleh <b>{', '.join(runner_genres)}</b>" if runner_genres else ""

    top_artist_row = by_artist.iloc[-1]
    top_media_row = by_media.iloc[0]
    top_media_share = (top_media_row["Quantity"] / total_tracks_sold * 100) if total_tracks_sold > 0 else 0

    top_dur_row = dur_genre.iloc[-1]
    top_countries_list = by_country_all.head(2)["BillingCountry"].tolist()
    top_countries_val = by_country_all.head(2)["sales"].sum()
    top_countries_share = (top_countries_val / total_revenue * 100) if total_revenue > 0 else 0

    st.markdown(
        f"""
        <div class="insight-box">
            <ul>
                <li><b>Dominasi Aliran Musik:</b> Genre <b>{top_genre_row['genreName']}</b> menempati urutan pertama dengan pendapatan
                <b>${top_genre_row['sales']:,.2f}</b> ({top_genre_share:.1f}% dari total){runner_text}.</li>
                <li><b>Artis Terlaris:</b> <b>{top_artist_row['artistName']}</b> menghasilkan kontribusi pendapatan terbesar senilai
                <b>${top_artist_row['sales']:,.2f}</b> ({int(top_artist_row['qty']):,} trek terjual).</li>
                <li><b>Preferensi Format Media &amp; Durasi:</b> Format <b>{top_media_row['mediaTypeName']}</b> mendominasi
                <b>{top_media_share:.1f}%</b> volume penjualan, sementara kategori <b>{top_dur_row['genreName']}</b> memiliki rata-rata durasi terpanjang sebesar <b>{top_dur_row['durationMinutes']:.2f} menit</b>.</li>
                <li><b>Pasar Geografis Utama:</b> <b>{' dan '.join(top_countries_list)}</b> menjadi penyumbang pendapatan terbesar dengan nilai gabungan
                <b>${top_countries_val:,.2f}</b> ({top_countries_share:.1f}% total pendapatan).</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_sql:
    st.subheader("📋 Eksplorasi Tabel Hasil Query SQL")
    pilihan_tabel = st.selectbox(
        "Pilih ringkasan hasil query SQL Chinook:",
        [
            "Penjualan & Rata-rata Durasi per Genre (Query 4)",
            "Top 10 Artis Terlaris (Query 5)",
            "Top 10 Album Terlaris (Query 6)",
            "Top 10 Pelanggan Pembelian Terbesar (Query 8)",
            "Preferensi Jenis Media (Query 9)",
        ],
    )
    if "Query 4" in pilihan_tabel:
        df_show = df_genre_dur
        fname = "ch_query4_genre_duration.csv"
    elif "Query 5" in pilihan_tabel:
        df_show = df_top_artist
        fname = "ch_query5_top_artists.csv"
    elif "Query 6" in pilihan_tabel:
        df_show = df_top_album
        fname = "ch_query6_top_albums.csv"
    elif "Query 8" in pilihan_tabel:
        df_show = df_top_cust
        fname = "ch_query8_top_customers.csv"
    else:
        df_show = df_media_pref
        fname = "ch_query9_mediatype.csv"

    st.dataframe(df_show, use_container_width=True, height=420)
    st.download_button(
        label="⬇️ Unduh Tabel SQL Ini (CSV)",
        data=df_show.to_csv(index=False).encode("utf-8"),
        file_name=fname,
        mime="text/csv",
    )