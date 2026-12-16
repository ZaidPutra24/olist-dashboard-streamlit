"""
app.py — Dashboard interaktif Olist (Gradio + Plotly)

Jalankan:
    python app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import gradio as gr

# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
CLEAN_DIR = Path("clean_data")
for f in ("orders_master.parquet", "seller_map.parquet"):
    if not (CLEAN_DIR / f).exists():
        raise SystemExit(f"'{CLEAN_DIR / f}' belum ada. Jalankan dulu: python prepare_data.py")

DF = pd.read_parquet(CLEAN_DIR / "orders_master.parquet")
SELLERS = pd.read_parquet(CLEAN_DIR / "seller_map.parquet")

ALL_CATS = "Semua Kategori"
STATES = sorted(DF["customer_state"].dropna().unique())
CATEGORIES = [ALL_CATS] + sorted(DF["main_category"].dropna().unique())
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MODE_ORDERS = "Pesanan & Hari Kirim per Kota"
MODE_SELLERS = "Konsentrasi Penjual (Seller)"
TEMPLATE = "plotly_white"
BRAZIL_CENTER = {"lat": -14.2, "lon": -51.9}


# --------------------------------------------------------------------------- #
# Helper
# --------------------------------------------------------------------------- #
def apply_filters(states, category, delivered_only) -> pd.DataFrame:
    df = DF
    if states:
        df = df[df["customer_state"].isin(states)]
    if category and category != ALL_CATS:
        df = df[df["main_category"] == category]
    if delivered_only:
        df = df[df["order_status"] == "delivered"]
    return df


def empty_fig(msg="Tidak ada data untuk filter yang dipilih", height=380) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color="gray"))
    fig.update_layout(template=TEMPLATE, height=height,
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


def fmt_money(v) -> str:
    return "-" if pd.isna(v) else f"R$ {v:,.0f}"


def fmt_num(v, nd=0, suffix="") -> str:
    return "-" if pd.isna(v) else f"{v:,.{nd}f}{suffix}"


def kpi_html(items) -> str:
    cards = "".join(
        f"""<div style="flex:1;min-width:170px;padding:16px 20px;border-radius:12px;
                        background:linear-gradient(135deg,#eef2ff,#e0e7ff);
                        box-shadow:0 1px 3px rgba(0,0,0,.08);">
              <div style="font-size:13px;color:#4b5563;">{label}</div>
              <div style="font-size:26px;font-weight:700;color:#1e3a8a;">{value}</div>
            </div>"""
        for label, value in items
    )
    return f'<div style="display:flex;gap:14px;flex-wrap:wrap;margin:6px 0 14px;">{cards}</div>'


def delivered_with_date(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["delivery_days"].notna()]


def late_rate(d: pd.DataFrame):
    return (1 - d["is_late"].mean()) * 100 if len(d) else np.nan


def scatter_map(df, **kw):
    """Gunakan scatter_mapbox (sesuai ketentuan); fallback aman untuk Plotly >= 5.24."""
    if hasattr(px, "scatter_mapbox"):
        fig = px.scatter_mapbox(df, mapbox_style="carto-positron", **kw)
        fig.update_layout(mapbox=dict(center=BRAZIL_CENTER, zoom=3.2))
    else:  # Plotly 6+ jika scatter_mapbox sudah dihapus
        fig = px.scatter_map(df, map_style="carto-positron", **kw)
        fig.update_layout(map=dict(center=BRAZIL_CENTER, zoom=3.2))
    fig.update_layout(height=560, margin=dict(l=0, r=0, t=0, b=0))
    return fig


# --------------------------------------------------------------------------- #
# Tab 1 — Peta
# --------------------------------------------------------------------------- #
def build_map(df, states, mode) -> go.Figure:
    if mode == MODE_SELLERS:
        s = SELLERS.dropna(subset=["lat", "lng"])
        if states:
            s = s[s["seller_state"].isin(states)]
        if s.empty:
            return empty_fig("Tidak ada seller untuk filter yang dipilih", 560)
        g = (s.groupby(["seller_state", "seller_city"], as_index=False)
               .agg(sellers=("seller_id", "nunique"), lat=("lat", "mean"), lng=("lng", "mean")))
        return scatter_map(
            g, lat="lat", lon="lng", size="sellers", color="sellers", size_max=40,
            color_continuous_scale="YlOrRd", hover_name="seller_city",
            hover_data={"seller_state": True, "sellers": True, "lat": False, "lng": False},
            labels={"sellers": "Jumlah Seller", "seller_state": "State"},
        )

    d = df.dropna(subset=["lat", "lng"])
    d = delivered_with_date(d)
    if d.empty:
        return empty_fig("Tidak ada data pengiriman untuk filter yang dipilih", 560)
    g = (d.groupby(["customer_state", "customer_city"], as_index=False)
           .agg(orders=("order_id", "nunique"), avg_days=("delivery_days", "mean"),
                lat=("lat", "mean"), lng=("lng", "mean")))
    g["avg_days"] = g["avg_days"].round(1)
    return scatter_map(
        g, lat="lat", lon="lng", size="orders", color="avg_days", size_max=40,
        color_continuous_scale="RdYlGn_r",
        range_color=(0, float(g["avg_days"].quantile(0.95))),
        hover_name="customer_city",
        hover_data={"customer_state": True, "orders": True, "avg_days": True,
                    "lat": False, "lng": False},
        labels={"orders": "Jumlah Order", "avg_days": "Rata-rata Hari Kirim",
                "customer_state": "State"},
    )


def build_state_bar(df) -> go.Figure:
    d = delivered_with_date(df)
    if d.empty:
        return empty_fig(height=500)
    g = (d.groupby("customer_state", as_index=False)
           .agg(avg_days=("delivery_days", "mean"), late_pct=("is_late", "mean")))
    g["late_pct"] *= 100
    g = g.sort_values("avg_days", ascending=False)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                        subplot_titles=("Rata-rata Hari Kirim", "% Keterlambatan"))
    fig.add_bar(x=g["customer_state"], y=g["avg_days"].round(1), name="Hari Kirim",
                marker_color="#4f46e5", row=1, col=1)
    fig.add_bar(x=g["customer_state"], y=g["late_pct"].round(1), name="% Terlambat",
                marker_color="#ef4444", row=2, col=1)
    fig.update_layout(template=TEMPLATE, height=500, showlegend=False,
                      title="Rata-rata Hari Kirim & % Keterlambatan per State")
    fig.update_yaxes(title_text="Hari", row=1, col=1)
    fig.update_yaxes(title_text="%", row=2, col=1)
    return fig


def update_tab1(states, category, delivered_only, mode):
    df = apply_filters(states, category, delivered_only)
    if df.empty:
        return kpi_html([("Total Revenue", "-"), ("Total Orders", "-"),
                         ("On-Time Delivery", "-"), ("Rata-rata Hari Kirim", "-")]), \
               empty_fig(height=560), empty_fig(height=500)
    d = delivered_with_date(df)
    kpis = kpi_html([
        ("Total Revenue", fmt_money(df["revenue"].sum())),
        ("Total Orders", fmt_num(df["order_id"].nunique())),
        ("On-Time Delivery Rate", fmt_num(late_rate(d), 1, "%")),
        ("Rata-rata Hari Kirim", fmt_num(d["delivery_days"].mean(), 1, " hari")),
    ])
    return kpis, build_map(df, states, mode), build_state_bar(df)


# --------------------------------------------------------------------------- #
# Tab 2 — Executive Sales
# --------------------------------------------------------------------------- #
def update_tab2(states, category, delivered_only):
    df = apply_filters(states, category, delivered_only)
    if df.empty:
        return (kpi_html([("Total Revenue", "-"), ("Total Orders", "-"),
                          ("Average Order Value", "-"), ("Unique Customers", "-")]),
                empty_fig(), empty_fig(), empty_fig())
    n_orders = df["order_id"].nunique()
    kpis = kpi_html([
        ("Total Revenue", fmt_money(df["revenue"].sum())),
        ("Total Orders", fmt_num(n_orders)),
        ("Average Order Value (AOV)", f"R$ {df['revenue'].sum() / n_orders:,.2f}"),
        ("Unique Customers", fmt_num(df["customer_unique_id"].nunique())),
    ])

    # Combo chart
    m = (df.groupby("purchase_month", as_index=False)
           .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
           .sort_values("purchase_month"))
    combo = make_subplots(specs=[[{"secondary_y": True}]])
    combo.add_bar(x=m["purchase_month"], y=m["revenue"], name="Revenue (R$)",
                  marker_color="#818cf8", secondary_y=False)
    combo.add_scatter(x=m["purchase_month"], y=m["orders"], name="Jumlah Pesanan",
                      mode="lines+markers", line=dict(color="#ef4444", width=3), secondary_y=True)
    combo.update_layout(template=TEMPLATE, height=420, title="Tren Revenue & Jumlah Pesanan per Bulan",
                        legend=dict(orientation="h", y=1.12))
    combo.update_yaxes(title_text="Revenue (R$)", secondary_y=False)
    combo.update_yaxes(title_text="Jumlah Pesanan", secondary_y=True)

    # Top 10 kategori
    cat = (df.groupby("main_category", as_index=False)["revenue"].sum()
             .nlargest(10, "revenue").sort_values("revenue"))
    top = px.bar(cat, x="revenue", y="main_category", orientation="h", template=TEMPLATE,
                 title="Top 10 Kategori Produk berdasarkan Revenue",
                 labels={"revenue": "Revenue (R$)", "main_category": "Kategori"},
                 color_discrete_sequence=["#4f46e5"])
    top.update_layout(height=420)

    # Donut
    pay = df.groupby("payment_type", as_index=False)["order_id"].nunique()
    donut = px.pie(pay, names="payment_type", values="order_id", hole=0.5, template=TEMPLATE,
                   title="Proporsi Metode Pembayaran")
    donut.update_layout(height=420)
    return kpis, combo, top, donut


# --------------------------------------------------------------------------- #
# Tab 3 — Logistics
# --------------------------------------------------------------------------- #
def update_tab3(states, category, delivered_only):
    df = apply_filters(states, category, delivered_only)
    d = delivered_with_date(df)
    if d.empty:
        return (kpi_html([("On-Time Delivery Rate", "-"), ("Avg. Delivery Time", "-"),
                          ("Avg. Freight Cost", "-"), ("Pesanan Terlambat", "-")]),
                empty_fig(), empty_fig())
    kpis = kpi_html([
        ("On-Time Delivery Rate", fmt_num(late_rate(d), 1, "%")),
        ("Avg. Delivery Time", fmt_num(d["delivery_days"].mean(), 1, " hari")),
        ("Avg. Freight Cost", f"R$ {d['freight_value'].mean():,.2f}"),
        ("Jumlah Pesanan Terlambat", fmt_num(d["is_late"].sum())),
    ])

    dd = d[d["delivery_days"] <= 60]  # potong ekor ekstrem agar histogram terbaca
    hist = px.histogram(dd, x="delivery_days", nbins=60, template=TEMPLATE,
                        title="Distribusi Durasi Pengiriman (≤ 60 hari)",
                        labels={"delivery_days": "Durasi Pengiriman (hari)"},
                        color_discrete_sequence=["#4f46e5"])
    hist.add_vline(x=d["delivery_days"].mean(), line_dash="dash", line_color="#ef4444",
                   annotation_text=f"Rata-rata {d['delivery_days'].mean():.1f}")
    hist.update_layout(height=420, yaxis_title="Jumlah Pesanan")

    sc = df.dropna(subset=["weight_g", "freight_value"])
    sc = sc[(sc["weight_g"] > 0) & (sc["freight_value"] > 0)]
    if sc.empty:
        return kpis, hist, empty_fig()
    if len(sc) > 5000:
        sc = sc.sample(5000, random_state=42)
    scatter = px.scatter(sc, x="weight_g", y="freight_value", opacity=0.45, template=TEMPLATE,
                         hover_data=["main_category", "customer_state"],
                         title="Berat Produk vs Ongkos Kirim (sampel maks. 5.000 order)",
                         labels={"weight_g": "Berat (gram)", "freight_value": "Ongkos Kirim (R$)"},
                         color_discrete_sequence=["#0ea5e9"])
    scatter.update_layout(height=420)
    return kpis, hist, scatter


# --------------------------------------------------------------------------- #
# Tab 4 — Customer Satisfaction
# --------------------------------------------------------------------------- #
def update_tab4(states, category, delivered_only):
    df = apply_filters(states, category, delivered_only)
    r = df.dropna(subset=["review_score"])
    if r.empty:
        return (kpi_html([("Average Review Score", "-"), ("5-Star Rate", "-"),
                          ("1-Star Rate", "-"), ("Total Reviews", "-")]),
                empty_fig(), empty_fig(), empty_fig())
    # Order dengan banyak review memiliki skor rata-rata (pecahan) -> dibulatkan utk distribusi bintang
    stars = r["review_score"].round().astype(int)
    kpis = kpi_html([
        ("Average Review Score", f"{r['review_score'].mean():.2f} / 5"),
        ("5-Star Rate", fmt_num((stars == 5).mean() * 100, 1, "%")),
        ("1-Star Rate", fmt_num((stars == 1).mean() * 100, 1, "%")),
        ("Total Reviews", fmt_num(len(r))),
    ])

    # Grouped bar: tepat waktu vs terlambat, per state (8 state dengan review terbanyak) + keseluruhan
    rd = delivered_with_date(r).copy()
    rd["Status"] = np.where(rd["is_late"], "Terlambat", "Tepat Waktu")
    if rd.empty:
        grouped = empty_fig("Belum ada pesanan terkirim untuk dibandingkan")
    else:
        top_states = rd["customer_state"].value_counts().head(8).index
        by_state = (rd[rd["customer_state"].isin(top_states)]
                    .groupby(["customer_state", "Status"], as_index=False)["review_score"].mean())
        overall = rd.groupby("Status", as_index=False)["review_score"].mean()
        overall["customer_state"] = "SEMUA"
        g = pd.concat([overall, by_state], ignore_index=True)
        grouped = px.bar(g, x="customer_state", y="review_score", color="Status", barmode="group",
                         template=TEMPLATE, title="Rata-rata Review Score: Tepat Waktu vs Terlambat",
                         labels={"customer_state": "State", "review_score": "Rata-rata Review Score"},
                         color_discrete_map={"Tepat Waktu": "#22c55e", "Terlambat": "#ef4444"})
        grouped.update_layout(height=420, yaxis_range=[0, 5])

    # Distribusi bintang
    dist = stars.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0).reset_index()
    dist.columns = ["Bintang", "Jumlah"]
    bar = px.bar(dist, x="Bintang", y="Jumlah", template=TEMPLATE, text="Jumlah",
                 title="Distribusi Rating Bintang", color_discrete_sequence=["#f59e0b"])
    bar.update_xaxes(type="category")
    bar.update_layout(height=420)

    # Heatmap hari x jam
    h = (df.groupby(["purchase_day", "purchase_hour"]).size().rename("n").reset_index()
           .pivot(index="purchase_day", columns="purchase_hour", values="n")
           .reindex(index=DAY_ORDER, columns=range(24)).fillna(0))
    heat = go.Figure(go.Heatmap(z=h.values, x=[f"{i:02d}" for i in range(24)], y=DAY_ORDER,
                                colorscale="Blues", colorbar=dict(title="Order"),
                                hovertemplate="%{y} jam %{x}:00<br>%{z} order<extra></extra>"))
    heat.update_layout(template=TEMPLATE, height=420, title="Pola Pembelian: Hari vs Jam",
                       yaxis=dict(autorange="reversed"), xaxis_title="Jam")
    return kpis, grouped, bar, heat


# --------------------------------------------------------------------------- #
# UI
# --------------------------------------------------------------------------- #
with gr.Blocks(theme=gr.themes.Soft(), title="Olist E-Commerce Dashboard") as demo:
    gr.Markdown("# 🛒 Olist Brazilian E-Commerce Dashboard\nFilter global di bawah ini "
                "memperbarui seluruh tab.")

    with gr.Row():
        state_dd = gr.Dropdown(STATES, value=[], multiselect=True, label="State (kosong = semua)", scale=3)
        cat_dd = gr.Dropdown(CATEGORIES, value=ALL_CATS, label="Kategori Produk", scale=3)
        deliv_cb = gr.Checkbox(value=True, label="Hanya Pesanan Delivered", scale=1)
    filters = [state_dd, cat_dd, deliv_cb]

    with gr.Tabs():
        with gr.Tab("🗺️ Peta Wilayah"):
            kpi1 = gr.HTML()
            map_mode = gr.Radio([MODE_ORDERS, MODE_SELLERS], value=MODE_ORDERS, label="Layer Peta")
            map_plot = gr.Plot(label="Peta Brasil")
            state_plot = gr.Plot()

        with gr.Tab("📊 Executive Sales Overview"):
            kpi2 = gr.HTML()
            combo_plot = gr.Plot()
            with gr.Row():
                topcat_plot = gr.Plot()
                donut_plot = gr.Plot()

        with gr.Tab("🚚 Logistics & Shipping"):
            kpi3 = gr.HTML()
            with gr.Row():
                hist_plot = gr.Plot()
                scatter_plot = gr.Plot()

        with gr.Tab("⭐ Customer Satisfaction"):
            kpi4 = gr.HTML()
            with gr.Row():
                grouped_plot = gr.Plot()
                stars_plot = gr.Plot()
            heat_plot = gr.Plot()

    specs = [
        (update_tab1, filters + [map_mode], [kpi1, map_plot, state_plot]),
        (update_tab2, filters, [kpi2, combo_plot, topcat_plot, donut_plot]),
        (update_tab3, filters, [kpi3, hist_plot, scatter_plot]),
        (update_tab4, filters, [kpi4, grouped_plot, stars_plot, heat_plot]),
    ]
    for fn, ins, outs in specs:
        for comp in ins:
            comp.change(fn, ins, outs, show_progress="hidden")
        demo.load(fn, ins, outs)

if __name__ == "__main__":
    demo.launch()
