import streamlit as st

from data import (
    ALL_CATS, MODE_ORDERS, MODE_SELLERS,
    load_data, get_filter_options,
    compute_tab1, compute_tab2, compute_tab3, compute_tab4,
)

st.set_page_config(
    page_title="Olist Commerce Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2f7 100%);
    color: #0f172a;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}
header[data-testid="stHeader"] {
    background: rgba(248,250,252,0.75);
    backdrop-filter: blur(8px);
}
#MainMenu, footer {visibility: hidden;}
div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}
div[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}
div[data-testid="stSidebar"] .stMultiSelect label,
div[data-testid="stSidebar"] .stSelectbox label,
div[data-testid="stSidebar"] .stCheckbox label,
div[data-testid="stSidebar"] .stRadio label {
    color: #cbd5e1 !important;
    font-weight: 500;
}
.brand {
    padding: 0.25rem 0 1rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    margin-bottom: 1rem;
}
.brand-badge {
    display: inline-block;
    background: rgba(99,102,241,0.18);
    color: #a5b4fc !important;
    padding: 0.3rem 0.7rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
}
.brand h1 {
    font-size: 1.45rem;
    line-height: 1.2;
    margin: 0;
    font-weight: 800;
    color: #f8fafc !important;
}
.brand p {
    margin: 0.45rem 0 0 0;
    color: #94a3b8 !important;
    font-size: 0.86rem;
    line-height: 1.5;
}
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94a3b8 !important;
    margin: 1rem 0 0.4rem 0;
}
.hero {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 20px;
    padding: 1.4rem 1.5rem;
    box-shadow: 0 4px 24px rgba(15, 23, 42, 0.04);
    margin-bottom: 1rem;
}
.hero-top {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    align-items: flex-start;
    flex-wrap: wrap;
}
.hero h2 {
    margin: 0;
    font-size: 1.75rem;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: -0.02em;
}
.hero p {
    margin: 0.4rem 0 0 0;
    color: #64748b;
    font-size: 0.95rem;
    line-height: 1.6;
    max-width: 760px;
}
.pill {
    background: #eef2ff;
    color: #4338ca;
    border: 1px solid #c7d2fe;
    padding: 0.45rem 0.85rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    white-space: nowrap;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.25rem 0 1rem 0;
}
.kpi-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 18px;
    padding: 1.1rem 1.15rem;
    box-shadow: 0 4px 20px rgba(15,23,42,0.03);
    min-height: 108px;
}
.kpi-label {
    font-size: 0.8rem;
    color: #64748b;
    font-weight: 600;
    margin-bottom: 0.45rem;
    line-height: 1.4;
}
.kpi-value {
    font-size: 1.75rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.kpi-note {
    margin-top: 0.45rem;
    font-size: 0.74rem;
    color: #94a3b8;
}
.card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 20px;
    padding: 1rem 1rem 0.2rem 1rem;
    box-shadow: 0 4px 24px rgba(15,23,42,0.04);
    margin-bottom: 1rem;
}
.card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #0f172a;
    margin: 0.1rem 0 0.2rem 0;
}
.card-sub {
    font-size: 0.8rem;
    color: #64748b;
    margin: 0 0 0.5rem 0;
}
div[data-testid="stPlotlyChart"] {
    background: transparent;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: transparent;
}
.stTabs [data-baseweb="tab"] {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 0.6rem 1rem;
    color: #475569;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: #eef2ff !important;
    border-color: #c7d2fe !important;
    color: #4338ca !important;
}
.info-banner {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    color: #475569;
    font-size: 0.86rem;
}
@media (max-width: 1100px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .kpi-grid { grid-template-columns: 1fr; }
    .hero h2 { font-size: 1.4rem; }
    .block-container { padding-left: 1rem; padding-right: 1rem; }
}
</style>
""",
    unsafe_allow_html=True,
)
# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_data():
    return load_data()


try:
    with st.spinner("Memuat data dashboard..."):
        DF, SELLERS = get_data()
except Exception as e:
    st.error("Gagal memuat data. Pastikan folder `clean_data/` tersedia di repository.")
    st.exception(e)
    st.stop()

STATES, CATEGORIES = get_filter_options(DF)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-badge">Commerce Intelligence</div>
            <h1>Olist Analytics</h1>
            <p>Dashboard performa e-commerce Brazil untuk memantau revenue, logistik, dan kepuasan pelanggan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-label">Navigasi</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigasi",
        ["Overview Peta", "Sales Performance", "Logistics", "Customer Satisfaction"],
        label_visibility="collapsed",
    )

    st.markdown('<div class="section-label">Filter Global</div>', unsafe_allow_html=True)
    selected_states = st.multiselect(
        "State",
        options=STATES,
        default=[],
        placeholder="Semua state",
    )
    selected_category = st.selectbox("Kategori Produk", options=CATEGORIES, index=0)
    delivered_only = st.checkbox("Hanya pesanan delivered", value=True)

    if page == "Overview Peta":
        st.markdown('<div class="section-label">Mode Peta</div>', unsafe_allow_html=True)
        map_mode = st.radio("Mode peta", [MODE_ORDERS, MODE_SELLERS], label_visibility="collapsed")
    else:
        map_mode = MODE_ORDERS

    st.markdown("---")
    st.caption("Sumber data: Olist Brazilian E-Commerce Dataset (cleaned parquet).")
# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def render_kpis(items):
    cards = []
    for label, value in items:
        cards.append(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-note">Berdasarkan filter aktif</div>
            </div>
            """
        )
    st.markdown(f'<div class="kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_hero(title, desc, badge):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-top">
                <div>
                    <h2>{title}</h2>
                    <p>{desc}</p>
                </div>
                <div class="pill">{badge}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def active_filter_label():
    state_txt = ", ".join(selected_states) if selected_states else "Semua state"
    cat_txt = selected_category if selected_category else ALL_CATS
    deliv_txt = "Delivered only" if delivered_only else "Semua status"
    return f"{state_txt} · {cat_txt} · {deliv_txt}"


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
badge = active_filter_label()

if page == "Overview Peta":
    render_hero(
        "Overview Wilayah",
        "Pantau sebaran pesanan, performa pengiriman, dan konsentrasi seller di seluruh Brazil.",
        badge,
    )
    kpis, map_fig, state_fig = compute_tab1(DF, SELLERS, selected_states, selected_category, delivered_only, map_mode)
    render_kpis(kpis)

    st.markdown('<div class="card"><div class="card-title">Peta Operasional</div><div class="card-sub">Ukuran dan warna titik menyesuaikan mode peta yang dipilih.</div>', unsafe_allow_html=True)
    st.plotly_chart(map_fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">Performa State</div><div class="card-sub">Bandingkan rata-rata hari kirim dan persentase keterlambatan per state.</div>', unsafe_allow_html=True)
    st.plotly_chart(state_fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "Sales Performance":
    render_hero(
        "Sales Performance",
        "Lihat tren revenue, volume pesanan, kategori teratas, dan komposisi metode pembayaran.",
        badge,
    )
    kpis, combo, topcat, donut = compute_tab2(DF, selected_states, selected_category, delivered_only)
    render_kpis(kpis)

    st.markdown('<div class="card"><div class="card-title">Tren Bulanan</div><div class="card-sub">Revenue (bar) dibandingkan jumlah pesanan (line) per bulan.</div>', unsafe_allow_html=True)
    st.plotly_chart(combo, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Kategori Teratas</div><div class="card-sub">10 kategori dengan revenue tertinggi.</div>', unsafe_allow_html=True)
        st.plotly_chart(topcat, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Metode Pembayaran</div><div class="card-sub">Distribusi order berdasarkan payment type.</div>', unsafe_allow_html=True)
        st.plotly_chart(donut, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

elif page == "Logistics":
    render_hero(
        "Logistics & Shipping",
        "Evaluasi ketepatan pengiriman, durasi delivery, biaya freight, dan hubungan berat dengan ongkir.",
        badge,
    )
    kpis, hist, scatter = compute_tab3(DF, selected_states, selected_category, delivered_only)
    render_kpis(kpis)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Distribusi Durasi Pengiriman</div><div class="card-sub">Fokus pada order dengan durasi sampai 60 hari untuk keterbacaan.</div>', unsafe_allow_html=True)
        st.plotly_chart(hist, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Berat vs Ongkos Kirim</div><div class="card-sub">Sampel hingga 5.000 order untuk menjaga performa render.</div>', unsafe_allow_html=True)
        st.plotly_chart(scatter, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="info-banner">Tip: gunakan filter state/kategori untuk melihat bottleneck logistik pada segmen tertentu.</div>', unsafe_allow_html=True)

elif page == "Customer Satisfaction":
    render_hero(
        "Customer Satisfaction",
        "Pahami kualitas pengalaman pelanggan lewat review score, dampak keterlambatan, dan pola waktu pembelian.",
        badge,
    )
    kpis, grouped, stars_bar, heat = compute_tab4(DF, selected_states, selected_category, delivered_only)
    render_kpis(kpis)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Dampak Keterlambatan</div><div class="card-sub">Perbandingan rata-rata review score: tepat waktu vs terlambat.</div>', unsafe_allow_html=True)
        st.plotly_chart(grouped, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Distribusi Rating</div><div class="card-sub">Sebaran jumlah review berdasarkan bintang.</div>', unsafe_allow_html=True)
        st.plotly_chart(stars_bar, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">Pola Pembelian</div><div class="card-sub">Heatmap volume order berdasarkan hari dan jam.</div>', unsafe_allow_html=True)
    st.plotly_chart(heat, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
