import streamlit as st

COLOR_PALETTE = [
    "#1D4ED8",  # Royal Blue
    "#0EA5E9",  # Sky Blue
    "#0D9488",  # Teal
    "#4F46E5",  # Indigo
    "#F59E0B",  # Amber
    "#10B981",  # Emerald
    "#6366F1",  # Soft Indigo
    "#EC4899",  # Rose
]


def inject_custom_css():
    st.markdown(
        """
        <style>
        /* Layout spacing */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1440px;
        }

        /* Hero Header Banner */
        .hero-banner {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #1D4ED8 100%);
            color: #FFFFFF;
            padding: 1.6rem 2rem;
            border-radius: 14px;
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
        }
        .hero-banner h1 {
            color: #FFFFFF !important;
            font-size: 1.85rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.02em;
        }
        .hero-banner p {
            color: #E2E8F0;
            font-size: 0.96rem;
            margin: 0;
            line-height: 1.5;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #F8FAFC;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.65rem;
            letter-spacing: 0.03em;
            text-transform: uppercase;
        }

        /* Metric Card Styling */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #1D4ED8;
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(29, 78, 216, 0.10);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.82rem;
            font-weight: 600;
            color: #475569;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.45rem;
            font-weight: 700;
            color: #0F172A;
        }

        /* Section Title Pill */
        .section-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-size: 1.12rem;
            font-weight: 700;
            color: #0F172A;
            margin: 1rem 0 0.6rem 0;
            padding-bottom: 0.35rem;
            border-bottom: 2px solid #E2E8F0;
        }

        /* Status Strip */
        .status-strip {
            background-color: #EFF6FF;
            border: 1px solid #BFDBFE;
            color: #1E3A8A;
            padding: 0.55rem 0.95rem;
            border-radius: 10px;
            font-size: 0.86rem;
            margin: 0.4rem 0 1rem 0;
        }

        /* Insight Card */
        .insight-box {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #0D9488;
            border-radius: 12px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        .insight-box ul {
            margin: 0;
            padding-left: 1.15rem;
        }
        .insight-box li {
            margin-bottom: 0.65rem;
            line-height: 1.55;
            color: #1E293B;
            font-size: 0.92rem;
        }

        /* Sidebar polish */
        section[data-testid="stSidebar"] {
            border-right: 1px solid #E2E8F0;
        }
        .sidebar-card {
            background: #F1F5F9;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.85rem;
            font-size: 0.82rem;
            color: #334155;
            margin-top: 0.75rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(badge: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="hero-badge">{badge}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_info(active_db: str = "Overview"):
    with st.sidebar:
        st.markdown("### 📊 BI Analytics Suite")
        st.caption("Basis Data untuk Statistika — UNY 2026")
        st.markdown(
            f"""
            <div class="sidebar-card">
                <b>Halaman Aktif:</b> {active_db}<br>
                <b>Tim Penyusun:</b> Kelompok 13<br>
                <b>Skema:</b> Classicmodels (8 tabel) &amp; Chinook (11 tabel)<br>
                <b>Engine:</b> MySQL / MariaDB + Plotly
            </div>
            """,
            unsafe_allow_html=True,
        )


def style_plotly_fig(fig, height: int = 380, show_legend: bool = False):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=16, r=16, t=48, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1E293B"),
        title=dict(font=dict(size=14, color="#0F172A"), x=0.01, xanchor="left"),
        showlegend=show_legend,
        hoverlabel=dict(bgcolor="#0F172A", font_size=12, font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#F1F5F9", zerolinecolor="#E2E8F0")
    return fig