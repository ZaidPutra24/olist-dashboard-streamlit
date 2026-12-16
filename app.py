import streamlit as st

from utils.data import (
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

:root {
  --bg: #F5F7FB;
  --surface: #FFFFFF;
  --surface-soft: #FBFCFE;
  --text: #172033;
  --text-secondary: #475569;
  --text-muted: #64748B;
  --border: #E2E8F0;
  --primary: #5145E5;
  --primary-soft: #EEF2FF;
  --primary-border: #C7D2FE;
  --success: #16A34A;
  --danger: #DC2626;
  --shadow: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px rgba(15, 23, 42, 0.04);
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: var(--text);
}
.stApp {
    background: var(--bg);
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1400px;
}
header[data-testid="stHeader"] {
    background: rgba(245,247,251,0.9);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid rgba(226,232,240,0.6);
}
#MainMenu, footer {visibility: hidden;}
p, li, span, label, .stMarkdown, .stCaption {
    color: var(--text);
}

/* Sidebar - light theme */
div[data-testid="stSidebar"] {
    background: var(--surface);
    border-right: 1px solid var(--border);
}
div[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem;
}
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
div[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] label {
    color: var(--text-secondary);
}
div[data-testid="stSidebar"] .stCaption, div[data-testid="stSidebar"] small {
    color: var(--text-muted) !important;
}
div[data-testid="stSidebar"] label p {
    color: var(--text) !important;
    font-weight: 600;
    font-size: 0.9rem;
}
div[data-testid="stSidebar"] [data-baseweb="select"] > div,
div[data-testid="stSidebar"] [data-baseweb="base-input"] > div {
    background: #FFFFFF !important;
    border-color: #CBD5E1 !important;
    color: var(--text) !important;
}
div[data-testid="stSidebar"] [data-baseweb="select"] span,
div[data-testid="stSidebar"] [data-baseweb="select"] input,
div[data-testid="stSidebar"] [data-baseweb="tag"] span {
    color: var(--text) !important;
}
div[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: #EEF2FF !important;
}
div[data-testid="stSidebar"] [data-baseweb="checkbox"] span {
    color: var(--text-secondary) !important;
}

/* Radio nav */
div[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    padding: 0.6rem 0.75rem;
    border-radius: 10px;
    margin-bottom: 0.2rem;
    border: 1px solid transparent;
    transition: all 0.15s ease;
}
div[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #F8FAFC;
    border-color: #EDF2F7;
}
div[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #334155 !important;
    font-weight: 500;
}
div[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: var(--primary-soft);
    border-color: var(--primary-border);
}
div[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: var(--primary) !important;
    font-weight: 700;
}

.brand {
    padding: 0.2rem 0 1.1rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1rem;
}
.brand-badge {
    display: inline-flex;
    align-items: center;
    background: #EEF2FF;
    color: #4338CA !important;
    padding: 0.35rem 0.75rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.85rem;
    border: 1px solid #C7D2FE;
}
.brand h1 {
    font-size: 1.5rem;
    line-height: 1.2;
    margin: 0;
    font-weight: 800;
    color: #172033 !important;
    letter-spacing: -0.02em;
}
.brand p {
    margin: 0.5rem 0 0 0;
    color: #64748B !important;
    font-size: 0.875rem;
    line-height: 1.6;
}
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748B !important;
    margin: 1.1rem 0 0.5rem 0;
}

/* Main content */
.hero {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem 1.6rem;
    box-shadow: var(--shadow);
    margin-bottom: 1.25rem;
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
    font-size: 1.85rem;
    font-weight: 800;
    color: #172033;
    letter-spacing: -0.02em;
}
.hero p {
    margin: 0.5rem 0 0 0;
    color: #475569;
    font-size: 0.95rem;
    line-height: 1.65;
    max-width: 760px;
}
.pill {
    background: #EEF2FF;
    color: #4338CA;
    border: 1px solid #C7D2FE;
    padding: 0.5rem 0.9rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    white-space: nowrap;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0 0 1.25rem 0;
}
.kpi-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem 1.25rem;
    box-shadow: var(--shadow);
    min-height: 112px;
}
.kpi-label {
    font-size: 0.82rem;
    color: #475569;
    font-weight: 600;
    margin-bottom: 0.5rem;
    line-height: 1.4;
}
.kpi-value {
    font-size: 1.9rem;
    font-weight: 800;
    color: #172033;
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.kpi-note {
    margin-top: 0.55rem;
    font-size: 0.74rem;
    color: #64748B;
}
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.1rem 1.1rem 0.25rem 1.1rem;
    box-shadow: var(--shadow);
    margin-bottom: 1rem;
}
.card-title {
    font-size: 1rem;
    font-weight: 700;
    color: #172033;
    margin: 0.1rem 0 0.25rem 0;
}
.card-sub {
    font-size: 0.82rem;
    color: #64748B;
    margin: 0 0 0.75rem 0;
    line-height: 1.5;
}
div[data-testid="stPlotlyChart"] {
    background: transparent;
}
.info-banner {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 1rem 1.1rem;
    color: #475569;
    font-size: 0.875rem;
    line-height: 1.5;
}

/* Inputs general */
div[data-baseweb="select"] > div {
    border-radius: 10px !important;
}
.stCheckbox label p {
    color: #334155 !important;
}

@media (max-width: 1100px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .kpi-grid { grid-template-columns: 1fr; }
    .hero h2 { font-size: 1.45rem; }
    .hero { padding: 1.1rem; }
    .block-container { padding-left: 0.9rem; padding-right: 0.9rem; }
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
        """<div class="brand">
<div class="brand-badge">
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" style="vertical-align:-2px;margin-right:6px;" xmlns="http://www.w3.org/2000/svg">
<path d="M3 3V21H21" stroke="#4338CA" stroke-width="2" stroke-linecap="round"/>
<path d="M7 16L10 11L13 14L18 7" stroke="#4338CA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
Commerce Intelligence
</div>
<h1>Olist Analytics</h1>
<p>Dashboard performa e-commerce Brazil untuk memantau revenue, logistik, dan kepuasan pelanggan.</p>
</div>""",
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
            f"""<div class="kpi-card">
<div class="kpi-label">{label}</div>
<div class="kpi-value">{value}</div>
<div class="kpi-note">Berdasarkan filter aktif</div>
</div>"""
        )
    st.markdown(f'<div class="kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_hero(title, desc, badge):
    st.markdown(
        f"""<div class="hero">
<div class="hero-top">
<div>
<h2>{title}</h2>
<p>{desc}</p>
</div>
<div class="pill">{badge}</div>
</div>
</div>""",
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
    st.plotly_chart(map_fig, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">Performa State</div><div class="card-sub">Bandingkan rata-rata hari kirim dan persentase keterlambatan per state.</div>', unsafe_allow_html=True)
    st.plotly_chart(state_fig, width='stretch')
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
    st.plotly_chart(combo, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card"><div class="card-title">Kategori Teratas</div><div class="card-sub">10 kategori dengan revenue tertinggi.</div>', unsafe_allow_html=True)
        st.plotly_chart(topcat, width='stretch')
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Metode Pembayaran</div><div class="card-sub">Distribusi order berdasarkan payment type.</div>', unsafe_allow_html=True)
        st.plotly_chart(donut, width='stretch')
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
        st.plotly_chart(hist, width='stretch')
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Berat vs Ongkos Kirim</div><div class="card-sub">Sampel hingga 5.000 order untuk menjaga performa render.</div>', unsafe_allow_html=True)
        st.plotly_chart(scatter, width='stretch')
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
        st.plotly_chart(grouped, width='stretch')
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><div class="card-title">Distribusi Rating</div><div class="card-sub">Sebaran jumlah review berdasarkan bintang.</div>', unsafe_allow_html=True)
        st.plotly_chart(stars_bar, width='stretch')
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">Pola Pembelian</div><div class="card-sub">Heatmap volume order berdasarkan hari dan jam.</div>', unsafe_allow_html=True)
    st.plotly_chart(heat, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)
