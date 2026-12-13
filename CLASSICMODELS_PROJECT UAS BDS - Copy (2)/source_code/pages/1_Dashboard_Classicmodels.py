import os
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from db_connection import run_query
from queries import classicmodels_queries as cq
from ui_style import COLOR_PALETTE, inject_custom_css, render_hero, render_sidebar_info, style_plotly_fig

st.set_page_config(page_title="Dashboard Classicmodels", page_icon="🚗", layout="wide")

inject_custom_css()
render_sidebar_info("Dashboard Classicmodels")

render_hero(
    badge="Database 1 • B2B Wholesale Replika Kendaraan Klasik",
    title="🚗 Dashboard Analitik Classicmodels",
    subtitle="Pemantauan kinerja penjualan, margin laba kotor, realisasi pembayaran pelanggan, ketepatan pengiriman, kinerja sales, dan valuasi stok inventaris.",
)

Q_INVENTORY_STOCK = """
    SELECT
        productLine,
        COUNT(productCode) AS jumlah_sku,
        SUM(quantityInStock) AS total_unit_stok,
        SUM(quantityInStock * buyPrice) AS nilai_stok
    FROM products
    GROUP BY productLine
    ORDER BY nilai_stok DESC
"""


@st.cache_data(ttl=300)
def load_classicmodels_data():
    df_base = run_query("DB_CLASSICMODELS", cq.Q1_BASE_SALES)
    df_pay = run_query("DB_CLASSICMODELS", cq.Q7_TOP_PAYMENTS)
    df_salesrep = run_query("DB_CLASSICMODELS", cq.Q9_SALES_REP_OFFICE)
    df_shipping = run_query("DB_CLASSICMODELS", cq.Q8_SHIPPING_PUNCTUALITY)
    df_pl_profit = run_query("DB_CLASSICMODELS", cq.Q4_PRODUCTLINE_PROFIT)
    df_top_prod = run_query("DB_CLASSICMODELS", cq.Q5_TOP_PRODUCTS_MARGIN)
    try:
        df_stock = run_query("DB_CLASSICMODELS", Q_INVENTORY_STOCK)
    except Exception:
        df_stock = pd.DataFrame(columns=["productLine", "jumlah_sku", "total_unit_stok", "nilai_stok"])
    return df_base, df_pay, df_salesrep, df_shipping, df_pl_profit, df_top_prod, df_stock


try:
    df, df_pay, df_salesrep, df_shipping, df_pl_profit, df_top_prod, df_stock = load_classicmodels_data()
except Exception as e:
    st.error(
        f"Gagal terhubung ke database Classicmodels. Pastikan XAMPP MySQL aktif dan file .env sudah sesuai. Detail: {e}"
    )
    st.stop()

# Daftar opsi filter
all_years = sorted(df["orderYear"].dropna().unique().tolist())
all_lines = sorted(df["productLine"].dropna().unique().tolist())
all_statuses = sorted(df["status"].dropna().unique().tolist())
all_countries = sorted(df["country"].dropna().unique().tolist())

if "cm_years" not in st.session_state:
    st.session_state.cm_years = all_years
if "cm_lines" not in st.session_state:
    st.session_state.cm_lines = all_lines
if "cm_statuses" not in st.session_state:
    st.session_state.cm_statuses = all_statuses
if "cm_countries" not in st.session_state:
    st.session_state.cm_countries = all_countries


def reset_cm_filters():
    st.session_state.cm_years = all_years
    st.session_state.cm_lines = all_lines
    st.session_state.cm_statuses = all_statuses
    st.session_state.cm_countries = all_countries


# Panel Filter Interaktif
with st.container(border=True):
    st.markdown("**🎛️ Panel Filter Dinamis**")
    f1, f2, f3, f4, f_btn = st.columns([1.0, 1.35, 1.15, 1.35, 0.75])
    with f1:
        sel_years = st.multiselect("Tahun Pesanan", all_years, key="cm_years")
    with f2:
        sel_lines = st.multiselect("Lini Produk (Product Line)", all_lines, key="cm_lines")
    with f3:
        sel_statuses = st.multiselect("Status Pesanan", all_statuses, key="cm_statuses")
    with f4:
        sel_countries = st.multiselect("Negara Pelanggan", all_countries, key="cm_countries")
    with f_btn:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        st.button("🔄 Reset", on_click=reset_cm_filters, use_container_width=True)

df_filtered = df[
    (df["orderYear"].isin(sel_years))
    & (df["productLine"].isin(sel_lines))
    & (df["status"].isin(sel_statuses))
    & (df["country"].isin(sel_countries))
]

if df_filtered.empty:
    st.warning(
        "Tidak ada data yang sesuai dengan kombinasi filter yang dipilih. Klik tombol **🔄 Reset** untuk menampilkan seluruh data."
    )
    st.stop()

df_pay_filtered = df_pay[df_pay["negara"].isin(sel_countries)]
df_stock_filtered = df_stock[df_stock["productLine"].isin(sel_lines)] if not df_stock.empty else df_stock

# Status Strip & Export Data Terfilter
st_info, st_dl = st.columns([3.5, 1])
with st_info:
    st.markdown(
        f"""
        <div class="status-strip">
            📌 Menampilkan <b>{len(df_filtered):,}</b> dari <b>{len(df):,}</b> baris item transaksi
            &nbsp;|&nbsp; Periode aktif: <b>{min(sel_years)}–{max(sel_years)}</b>
            &nbsp;|&nbsp; Lini Produk: <b>{len(sel_lines)}/{len(all_lines)}</b>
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
        file_name="classicmodels_filtered.csv",
        mime="text/csv",
        use_container_width=True,
    )

# Hitung 5 KPI Utama (Selaras dengan Bab 2.4.1 & 2.5.1 Laporan)
total_sales = df_filtered["revenue"].sum()
total_profit = df_filtered["grossProfit"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
total_orders = df_filtered["orderNumber"].nunique()
total_customers = df_filtered["customerNumber"].nunique()
total_payments = df_pay_filtered["total_pembayaran"].sum()
total_stock_val = df_stock_filtered["nilai_stok"].sum() if not df_stock_filtered.empty else 0
total_stock_units = df_stock_filtered["total_unit_stok"].sum() if not df_stock_filtered.empty else 0

order_uniq = df_filtered[["orderNumber", "status", "ketepatanKirim"]].drop_duplicates()
on_time_count = order_uniq["ketepatanKirim"].astype(str).str.contains("Tepat|On", case=False, na=False).sum()
on_time_pct = (on_time_count / len(order_uniq) * 100) if len(order_uniq) > 0 else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Penjualan", f"${total_sales:,.2f}", f"Margin {profit_margin:.1f}% (${total_profit:,.0f})")
k2.metric("Realisasi Pembayaran", f"${total_payments:,.2f}", f"{len(df_pay_filtered):,} pelanggan tercatat")
k3.metric("Jumlah Pesanan", f"{total_orders:,}", f"{on_time_pct:.1f}% tepat waktu")
k4.metric("Pelanggan Aktif", f"{total_customers:,}", f"{df_filtered['country'].nunique()} negara")
k5.metric("Nilai Stok Inventaris", f"${total_stock_val:,.2f}", f"{int(total_stock_units):,} unit stok")

# Kontrol Interaksi Visualisasi
with st.expander("⚙️ Pengaturan Interaktivitas Grafik (Top-N, Metrik Tren, & Mode Tampilan)", expanded=True):
    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.2, 1.3, 1.2, 1.3])
    with ctrl1:
        top_n = st.slider("Jumlah Peringkat (Top-N)", min_value=5, max_value=15, value=10, step=1, key="cm_topn")
    with ctrl2:
        trend_metric = st.radio(
            "Metrik Tren Bulanan",
            ["Pendapatan (USD)", "Laba Kotor (USD)", "Jumlah Pesanan"],
            horizontal=True,
            key="cm_trend_metric",
        )
    with ctrl3:
        geo_mode = st.radio(
            "Visualisasi Negara",
            ["Bar Chart", "Peta Dunia"],
            horizontal=True,
            key="cm_geo_mode",
        )
    with ctrl4:
        donut_mode = st.radio(
            "Proporsi Pesanan",
            ["Ketepatan Kirim", "Status Pesanan"],
            horizontal=True,
            key="cm_donut_mode",
        )

# Persiapan Agregasi Grafik
if trend_metric == "Pendapatan (USD)":
    trend = df_filtered.groupby("orderMonth", as_index=False)["revenue"].sum().sort_values("orderMonth")
    y_col, y_lbl, fmt_hover = "revenue", "Pendapatan (USD)", "$%{y:,.2f}"
elif trend_metric == "Laba Kotor (USD)":
    trend = df_filtered.groupby("orderMonth", as_index=False)["grossProfit"].sum().sort_values("orderMonth")
    y_col, y_lbl, fmt_hover = "grossProfit", "Laba Kotor (USD)", "$%{y:,.2f}"
else:
    trend = df_filtered.groupby("orderMonth", as_index=False)["orderNumber"].nunique().sort_values("orderMonth")
    y_col, y_lbl, fmt_hover = "orderNumber", "Jumlah Pesanan", "%{y:,} pesanan"

prod_line = (
    df_filtered.groupby("productLine", as_index=False)
    .agg(total_penjualan=("revenue", "sum"), laba_kotor=("grossProfit", "sum"))
    .sort_values("total_penjualan", ascending=True)
)
prod_line["margin_pct"] = (prod_line["laba_kotor"] / prod_line["total_penjualan"] * 100).round(1)

top_country_all = (
    df_filtered.groupby("country", as_index=False)
    .agg(revenue=("revenue", "sum"), orders=("orderNumber", "nunique"), customers=("customerNumber", "nunique"))
    .sort_values("revenue", ascending=False)
)
top_country = top_country_all.head(top_n)

top_pay = df_pay_filtered.head(top_n).sort_values("total_pembayaran", ascending=True)

rep_df = (
    df_filtered.dropna(subset=["salesRepName"])
    .groupby(["salesRepName", "officeCity"], as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=True)
    .tail(top_n)
)

# Tabs Utama (Semua visualisasi dapat diakses dalam tampilan lengkap maupun per kategori)
tab_all, tab_sql = st.tabs(["📈 Visualisasi Analitik & Insight", "📋 Tabel Hasil Analisis SQL & Ekspor"])

with tab_all:
    # Baris 1: Tren & Lini Produk
    c1, c2 = st.columns([1.25, 1], gap="medium")
    with c1:
        with st.container(border=True):
            fig_trend = px.area(
                trend,
                x="orderMonth",
                y=y_col,
                markers=True,
                title=f"Tren {trend_metric} Bulanan",
                labels={"orderMonth": "Periode (Bulan)", y_col: y_lbl},
            )
            fig_trend.update_traces(
                line=dict(color="#1D4ED8", width=2.5),
                fillcolor="rgba(29, 78, 216, 0.12)",
                hovertemplate=f"<b>%{{x}}</b><br>{y_lbl}: {fmt_hover}<extra></extra>",
            )
            st.plotly_chart(style_plotly_fig(fig_trend, height=370), use_container_width=True)

    with c2:
        with st.container(border=True):
            fig_line = px.bar(
                prod_line,
                x="total_penjualan",
                y="productLine",
                orientation="h",
                color="laba_kotor",
                color_continuous_scale="Blues",
                custom_data=["laba_kotor", "margin_pct"],
                title="Penjualan & Laba Kotor per Product Line",
                labels={
                    "total_penjualan": "Penjualan (USD)",
                    "productLine": "",
                    "laba_kotor": "Laba Kotor",
                },
            )
            fig_line.update_traces(
                hovertemplate=(
                    "<b>%{y}</b><br>Penjualan: $%{x:,.2f}<br>"
                    "Laba Kotor: $%{customdata[0]:,.2f}<br>Margin: %{customdata[1]}%<extra></extra>"
                )
            )
            st.plotly_chart(style_plotly_fig(fig_line, height=370), use_container_width=True)

    # Baris 2: Negara & Pelanggan Pembayaran Terbesar
    c3, c4 = st.columns(2, gap="medium")
    with c3:
        with st.container(border=True):
            if geo_mode == "Bar Chart":
                fig_country = px.bar(
                    top_country,
                    x="country",
                    y="revenue",
                    color="revenue",
                    color_continuous_scale="Teal",
                    custom_data=["orders", "customers"],
                    title=f"Top {top_n} Negara Kontributor Penjualan",
                    labels={"country": "Negara", "revenue": "Penjualan (USD)"},
                )
                fig_country.update_traces(
                    hovertemplate=(
                        "<b>%{x}</b><br>Penjualan: $%{y:,.2f}<br>"
                        "Pesanan: %{customdata[0]:,}<br>Pelanggan: %{customdata[1]:,}<extra></extra>"
                    )
                )
                fig_country.update_coloraxes(showscale=False)
                st.plotly_chart(style_plotly_fig(fig_country, height=370), use_container_width=True)
            else:
                fig_map = px.choropleth(
                    top_country_all,
                    locations="country",
                    locationmode="country names",
                    color="revenue",
                    hover_name="country",
                    hover_data={"revenue": ":$,.2f", "orders": True, "customers": True, "country": False},
                    color_continuous_scale="Blues",
                    title="Sebaran Geografis Penjualan Pelanggan (Global)",
                )
                fig_map.update_geos(showframe=False, showcoastlines=True, coastlinecolor="#CBD5E1")
                st.plotly_chart(style_plotly_fig(fig_map, height=370), use_container_width=True)

    with c4:
        with st.container(border=True):
            fig_pay = px.bar(
                top_pay,
                x="total_pembayaran",
                y="nama_pelanggan",
                orientation="h",
                color="total_pembayaran",
                color_continuous_scale="Blues",
                title=f"Top {top_n} Pelanggan Berdasarkan Realisasi Pembayaran",
                labels={"total_pembayaran": "Total Pembayaran (USD)", "nama_pelanggan": ""},
            )
            fig_pay.update_traces(
                hovertemplate="<b>%{y}</b><br>Total Pembayaran: $%{x:,.2f}<extra></extra>"
            )
            fig_pay.update_coloraxes(showscale=False)
            st.plotly_chart(style_plotly_fig(fig_pay, height=370), use_container_width=True)

    # Baris 3: Pengiriman/Status & Sales Rep
    c5, c6 = st.columns([0.95, 1.25], gap="medium")
    with c5:
        with st.container(border=True):
            if donut_mode == "Ketepatan Kirim":
                ship_summary = order_uniq.groupby("ketepatanKirim", as_index=False)["orderNumber"].count()
                fig_ship = px.pie(
                    ship_summary,
                    names="ketepatanKirim",
                    values="orderNumber",
                    hole=0.52,
                    color_discrete_sequence=COLOR_PALETTE,
                    title="Proporsi Ketepatan Pengiriman Pesanan",
                    labels={"ketepatanKirim": "Ketepatan Kirim", "orderNumber": "Jumlah Pesanan"},
                )
            else:
                status_summary = order_uniq.groupby("status", as_index=False)["orderNumber"].count()
                fig_ship = px.pie(
                    status_summary,
                    names="status",
                    values="orderNumber",
                    hole=0.52,
                    color_discrete_sequence=COLOR_PALETTE,
                    title="Proporsi Status Pesanan (Orders Status)",
                    labels={"status": "Status Pesanan", "orderNumber": "Jumlah Pesanan"},
                )
            fig_ship.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(style_plotly_fig(fig_ship, height=370, show_legend=True), use_container_width=True)

    with c6:
        with st.container(border=True):
            fig_rep = px.bar(
                rep_df,
                x="revenue",
                y="salesRepName",
                color="officeCity",
                orientation="h",
                color_discrete_sequence=COLOR_PALETTE,
                title=f"Top {top_n} Kinerja Sales Representative & Kantor Cabang",
                labels={"revenue": "Penjualan (USD)", "salesRepName": "", "officeCity": "Kantor"},
            )
            fig_rep.update_traces(
                hovertemplate="<b>%{y}</b><br>Penjualan: $%{x:,.2f}<extra></extra>"
            )
            st.plotly_chart(style_plotly_fig(fig_rep, height=370, show_legend=True), use_container_width=True)

    # Baris 4: Nilai Stok Inventaris (Sesuai Bab 2.4.1 Laporan) + Insight Dinamis
    c7, c8 = st.columns([1.15, 1], gap="medium")
    with c7:
        with st.container(border=True):
            if not df_stock_filtered.empty:
                stock_plot = df_stock_filtered.sort_values("nilai_stok", ascending=False)
                fig_stock = px.bar(
                    stock_plot,
                    x="productLine",
                    y="nilai_stok",
                    color="total_unit_stok",
                    color_continuous_scale="Teal",
                    custom_data=["total_unit_stok", "jumlah_sku"],
                    title="Valuasi Nilai Stok Inventaris per Lini Produk",
                    labels={
                        "productLine": "Lini Produk",
                        "nilai_stok": "Nilai Stok (USD)",
                        "total_unit_stok": "Unit Stok",
                    },
                )
                fig_stock.update_traces(
                    hovertemplate=(
                        "<b>%{x}</b><br>Nilai Stok: $%{y:,.2f}<br>"
                        "Total Unit: %{customdata[0]:,}<br>Jumlah SKU: %{customdata[1]:,}<extra></extra>"
                    )
                )
                st.plotly_chart(style_plotly_fig(fig_stock, height=360), use_container_width=True)
            else:
                st.info("Data stok inventaris belum tersedia pada query.")

    with c8:
        st.markdown('<div class="section-header">💡 Insight Utama (Dinamis Sesuai Filter)</div>', unsafe_allow_html=True)
        top_pl = prod_line.iloc[-1]
        top_pl_share = (top_pl["total_penjualan"] / total_sales * 100) if total_sales > 0 else 0
        top_ctry = top_country.iloc[0]
        top_ctry_share = (top_ctry["revenue"] / total_sales * 100) if total_sales > 0 else 0
        top_payer = df_pay_filtered.iloc[0]["nama_pelanggan"] if not df_pay_filtered.empty else "-"
        top_payer_val = df_pay_filtered.iloc[0]["total_pembayaran"] if not df_pay_filtered.empty else 0

        monthly_rev = df_filtered.groupby("orderMonth", as_index=False)["revenue"].sum()
        peak_row = monthly_rev.loc[monthly_rev["revenue"].idxmax()]
        top_stock_line = (
            df_stock_filtered.sort_values("nilai_stok", ascending=False).iloc[0]["productLine"]
            if not df_stock_filtered.empty
            else "-"
        )

        st.markdown(
            f"""
            <div class="insight-box">
                <ul>
                    <li><b>Dominasi Lini Produk:</b> Kategori <b>{top_pl['productLine']}</b> memimpin dengan penjualan
                    <b>${top_pl['total_penjualan']:,.2f}</b> ({top_pl_share:.1f}% dari total) dan margin laba kotor <b>{top_pl['margin_pct']:.1f}%</b>.</li>
                    <li><b>Konsentrasi Pasar Geografis:</b> <b>{top_ctry['country']}</b> menjadi kontributor utama senilai
                    <b>${top_ctry['revenue']:,.2f}</b> ({top_ctry_share:.1f}% pangsa penjualan).</li>
                    <li><b>Pelanggan Pembayaran Tertinggi:</b> <b>{top_payer}</b> mencatat akumulasi realisasi pembayaran terbesar sebesar
                    <b>${top_payer_val:,.2f}</b>.</li>
                    <li><b>Puncak Musiman &amp; Pengiriman:</b> Puncak pendapatan terjadi pada bulan <b>{peak_row['orderMonth']}</b>
                    (<b>${peak_row['revenue']:,.2f}</b>), dengan tingkat ketepatan pengiriman sebesar <b>{on_time_pct:.1f}%</b>.</li>
                    <li><b>Valuasi Inventaris:</b> Total nilai stok mencapai <b>${total_stock_val:,.2f}</b> dengan porsi nilai inventaris terbesar pada lini <b>{top_stock_line}</b>.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab_sql:
    st.subheader("📋 Eksplorasi Tabel Hasil Query SQL")
    pilihan_tabel = st.selectbox(
        "Pilih ringkasan hasil query SQL Classicmodels:",
        [
            "Performa & Margin per Lini Produk (Query 4)",
            "Top 10 Produk & Margin MSRP (Query 5)",
            "Realisasi Pembayaran per Pelanggan (Query 7)",
            "Ketepatan Pengiriman & Status Pesanan (Query 8)",
            "Kinerja Sales Representative per Kantor (Query 9)",
            "Valuasi Nilai Stok Inventaris per Lini Produk (Inventory)",
        ],
    )
    if "Query 4" in pilihan_tabel:
        df_show = df_pl_profit
        fname = "cm_query4_productline_profit.csv"
    elif "Query 5" in pilihan_tabel:
        df_show = df_top_prod
        fname = "cm_query5_top_products.csv"
    elif "Query 7" in pilihan_tabel:
        df_show = df_pay_filtered
        fname = "cm_query7_payments.csv"
    elif "Query 8" in pilihan_tabel:
        df_show = df_shipping
        fname = "cm_query8_shipping.csv"
    elif "Query 9" in pilihan_tabel:
        df_show = df_salesrep
        fname = "cm_query9_salesrep.csv"
    else:
        df_show = df_stock_filtered
        fname = "cm_inventory_stock.csv"

    st.dataframe(df_show, use_container_width=True, height=420)
    st.download_button(
        label="⬇️ Unduh Tabel SQL Ini (CSV)",
        data=df_show.to_csv(index=False).encode("utf-8"),
        file_name=fname,
        mime="text/csv",
    )