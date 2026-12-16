from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

CLEAN_DIR = Path("clean_data")

ALL_CATS = "Semua Kategori"
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MODE_ORDERS = "Pesanan & Hari Kirim per Kota"
MODE_SELLERS = "Konsentrasi Penjual (Seller)"
TEMPLATE = "plotly_white"
BRAZIL_CENTER = {"lat": -14.2, "lon": -51.9}

PALETTE = {
    "primary": "#4F46E5",
    "primary_soft": "#818CF8",
    "danger": "#EF4444",
    "success": "#10B981",
    "amber": "#F59E0B",
    "sky": "#0EA5E9",
    "ink": "#0F172A",
}


def load_data():
    for f in ("orders_master.parquet", "seller_map.parquet"):
        if not (CLEAN_DIR / f).exists():
            raise FileNotFoundError(f"'{CLEAN_DIR / f}' belum ada. Jalankan dulu: python prepare_data.py")
    df = pd.read_parquet(CLEAN_DIR / "orders_master.parquet")
    sellers = pd.read_parquet(CLEAN_DIR / "seller_map.parquet")
    return df, sellers


def get_filter_options(df):
    states = sorted(df["customer_state"].dropna().unique())
    categories = [ALL_CATS] + sorted(df["main_category"].dropna().unique())
    return states, categories


def apply_filters(df, states, category, delivered_only) -> pd.DataFrame:
    out = df
    if states:
        out = out[out["customer_state"].isin(states)]
    if category and category != ALL_CATS:
        out = out[out["main_category"] == category]
    if delivered_only:
        out = out[out["order_status"] == "delivered"]
    return out


def empty_fig(msg="Tidak ada data untuk filter yang dipilih", height=380) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=15, color="#64748B", family="Plus Jakarta Sans"))
    fig.update_layout(template=TEMPLATE, height=height,
                      xaxis=dict(visible=False), yaxis=dict(visible=False),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig


def style_fig(fig, height=420, title=None):
    fig.update_layout(
        template=TEMPLATE,
        height=height,
        title=dict(text=title, font=dict(size=15, color="#172033", family="Plus Jakarta Sans", weight=700)) if title else None,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#334155", size=12),
        margin=dict(l=20, r=20, t=50 if title else 20, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text="", font=dict(color="#334155")),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="Plus Jakarta Sans", font_color="#172033")
    )
    fig.update_xaxes(gridcolor="#E2E8F0", zeroline=False, tickfont=dict(color="#475569"), title_font=dict(color="#172033"))
    fig.update_yaxes(gridcolor="#E2E8F0", zeroline=False, tickfont=dict(color="#475569"), title_font=dict(color="#172033"))
    return fig


def fmt_money(v) -> str:
    return "-" if pd.isna(v) else f"R$ {v:,.0f}"


def fmt_num(v, nd=0, suffix="") -> str:
    return "-" if pd.isna(v) else f"{v:,.{nd}f}{suffix}"


def delivered_with_date(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["delivery_days"].notna()]


def late_rate(d: pd.DataFrame):
    return (1 - d["is_late"].mean()) * 100 if len(d) else np.nan


def scatter_map(df, **kw):
    """Peta tanpa WebGL2 / tile server: scattergeo (canvas/SVG).

    Mapbox/MapLibre Plotly butuh WebGL2. Banyak browser/HP/VM tidak punya,
    sehingga peta kosong. Geo plot tidak butuh WebGL2 dan tidak butuh internet tile.
    """
    fig = px.scatter_geo(df, scope="south america", **kw)
    fig.update_geos(
        visible=True,
        showcoastlines=True,
        coastlinecolor="#CBD5E1",
        showland=True,
        landcolor="#F8FAFC",
        showocean=True,
        oceancolor="#EFF6FF",
        showlakes=False,
        showcountries=True,
        countrycolor="#E2E8F0",
        projection_type="mercator",
    )
    fig.update_layout(
        height=560,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#334155", size=12),
        hoverlabel=dict(bgcolor="white", font_color="#172033", font_size=13),
    )
    return fig
# --------------------------------------------------------------------------- #
# Tab 1 - Peta
# --------------------------------------------------------------------------- #
def build_map(df, sellers, states, mode) -> go.Figure:
    if mode == MODE_SELLERS:
        s = sellers.dropna(subset=["lat", "lng"])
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
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                        subplot_titles=("Rata-rata Hari Kirim", "% Keterlambatan"))
    fig.add_bar(x=g["customer_state"], y=g["avg_days"].round(1), name="Hari Kirim",
                marker_color=PALETTE["primary"], row=1, col=1)
    fig.add_bar(x=g["customer_state"], y=g["late_pct"].round(1), name="% Terlambat",
                marker_color=PALETTE["danger"], row=2, col=1)
    fig.update_layout(showlegend=False)
    style_fig(fig, height=500, title="Rata-rata Hari Kirim & % Keterlambatan per State")
    fig.update_yaxes(title_text="Hari", row=1, col=1)
    fig.update_yaxes(title_text="%", row=2, col=1)
    return fig


def compute_tab1(df, sellers, states, category, delivered_only, mode):
    f = apply_filters(df, states, category, delivered_only)
    if f.empty:
        kpis = [
            ("Total Revenue", "-"), ("Total Orders", "-"),
            ("On-Time Delivery", "-"), ("Rata-rata Hari Kirim", "-"),
        ]
        return kpis, empty_fig(height=560), empty_fig(height=500)
    d = delivered_with_date(f)
    kpis = [
        ("Total Revenue", fmt_money(f["revenue"].sum())),
        ("Total Orders", fmt_num(f["order_id"].nunique())),
        ("On-Time Delivery Rate", fmt_num(late_rate(d), 1, "%")),
        ("Rata-rata Hari Kirim", fmt_num(d["delivery_days"].mean(), 1, " hari")),
    ]
    return kpis, build_map(f, sellers, states, mode), build_state_bar(f)


# --------------------------------------------------------------------------- #
# Tab 2 - Executive Sales
# --------------------------------------------------------------------------- #
def compute_tab2(df, states, category, delivered_only):
    f = apply_filters(df, states, category, delivered_only)
    if f.empty:
        kpis = [("Total Revenue", "-"), ("Total Orders", "-"),
                ("Average Order Value", "-"), ("Unique Customers", "-")]
        return kpis, empty_fig(), empty_fig(), empty_fig()
    n_orders = f["order_id"].nunique()
    kpis = [
        ("Total Revenue", fmt_money(f["revenue"].sum())),
        ("Total Orders", fmt_num(n_orders)),
        ("Average Order Value (AOV)", f"R$ {f['revenue'].sum() / n_orders:,.2f}"),
        ("Unique Customers", fmt_num(f["customer_unique_id"].nunique())),
    ]

    m = (f.groupby("purchase_month", as_index=False)
           .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
           .sort_values("purchase_month"))
    combo = make_subplots(specs=[[{"secondary_y": True}]])
    combo.add_bar(x=m["purchase_month"], y=m["revenue"], name="Revenue (R$)",
                  marker_color=PALETTE["primary_soft"], secondary_y=False)
    combo.add_scatter(x=m["purchase_month"], y=m["orders"], name="Jumlah Pesanan",
                      mode="lines+markers", line=dict(color=PALETTE["danger"], width=3),
                      secondary_y=True)
    style_fig(combo, height=420, title="Tren Revenue & Jumlah Pesanan per Bulan")
    combo.update_yaxes(title_text="Revenue (R$)", secondary_y=False)
    combo.update_yaxes(title_text="Jumlah Pesanan", secondary_y=True)

    cat = (f.groupby("main_category", as_index=False)["revenue"].sum()
             .nlargest(10, "revenue").sort_values("revenue"))
    top = px.bar(cat, x="revenue", y="main_category", orientation="h",
                 labels={"revenue": "Revenue (R$)", "main_category": "Kategori"},
                 color_discrete_sequence=[PALETTE["primary"]])
    style_fig(top, height=420, title="Top 10 Kategori Produk berdasarkan Revenue")

    pay = f.groupby("payment_type", as_index=False)["order_id"].nunique()
    donut = px.pie(pay, names="payment_type", values="order_id", hole=0.58,
                   color_discrete_sequence=px.colors.qualitative.Set2)
    style_fig(donut, height=420, title="Proporsi Metode Pembayaran")
    donut.update_traces(textposition="inside", textinfo="percent+label")
    return kpis, combo, top, donut


# --------------------------------------------------------------------------- #
# Tab 3 - Logistics
# --------------------------------------------------------------------------- #
def compute_tab3(df, states, category, delivered_only):
    f = apply_filters(df, states, category, delivered_only)
    d = delivered_with_date(f)
    if d.empty:
        kpis = [("On-Time Delivery Rate", "-"), ("Avg. Delivery Time", "-"),
                ("Avg. Freight Cost", "-"), ("Pesanan Terlambat", "-")]
        return kpis, empty_fig(), empty_fig()
    kpis = [
        ("On-Time Delivery Rate", fmt_num(late_rate(d), 1, "%")),
        ("Avg. Delivery Time", fmt_num(d["delivery_days"].mean(), 1, " hari")),
        ("Avg. Freight Cost", f"R$ {d['freight_value'].mean():,.2f}"),
        ("Jumlah Pesanan Terlambat", fmt_num(d["is_late"].sum())),
    ]

    dd = d[d["delivery_days"] <= 60]
    hist = px.histogram(dd, x="delivery_days", nbins=60,
                        labels={"delivery_days": "Durasi Pengiriman (hari)"},
                        color_discrete_sequence=[PALETTE["primary"]])
    hist.add_vline(x=d["delivery_days"].mean(), line_dash="dash", line_color=PALETTE["danger"],
                   annotation_text=f"Rata-rata {d['delivery_days'].mean():.1f} hari",
                   annotation_position="top right")
    style_fig(hist, height=420, title="Distribusi Durasi Pengiriman (≤ 60 hari)")
    hist.update_layout(yaxis_title="Jumlah Pesanan")

    sc = f.dropna(subset=["weight_g", "freight_value"])
    sc = sc[(sc["weight_g"] > 0) & (sc["freight_value"] > 0)]
    if sc.empty:
        return kpis, hist, empty_fig()
    if len(sc) > 5000:
        sc = sc.sample(5000, random_state=42)
    scatter = px.scatter(sc, x="weight_g", y="freight_value", opacity=0.45,
                         hover_data=["main_category", "customer_state"],
                         labels={"weight_g": "Berat (gram)", "freight_value": "Ongkos Kirim (R$)"},
                         color_discrete_sequence=[PALETTE["sky"]])
    style_fig(scatter, height=420, title="Berat Produk vs Ongkos Kirim (sampel maks. 5.000 order)")
    return kpis, hist, scatter


# --------------------------------------------------------------------------- #
# Tab 4 - Customer Satisfaction
# --------------------------------------------------------------------------- #
def compute_tab4(df, states, category, delivered_only):
    f = apply_filters(df, states, category, delivered_only)
    r = f.dropna(subset=["review_score"])
    if r.empty:
        kpis = [("Average Review Score", "-"), ("5-Star Rate", "-"),
                ("1-Star Rate", "-"), ("Total Reviews", "-")]
        return kpis, empty_fig(), empty_fig(), empty_fig()
    stars = r["review_score"].round().astype(int)
    kpis = [
        ("Average Review Score", f"{r['review_score'].mean():.2f} / 5"),
        ("5-Star Rate", fmt_num((stars == 5).mean() * 100, 1, "%")),
        ("1-Star Rate", fmt_num((stars == 1).mean() * 100, 1, "%")),
        ("Total Reviews", fmt_num(len(r))),
    ]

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
                         labels={"customer_state": "State", "review_score": "Rata-rata Review Score"},
                         color_discrete_map={"Tepat Waktu": PALETTE["success"], "Terlambat": PALETTE["danger"]})
        style_fig(grouped, height=420, title="Rata-rata Review Score: Tepat Waktu vs Terlambat")
        grouped.update_layout(yaxis_range=[0, 5])

    dist = stars.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0).reset_index()
    dist.columns = ["Bintang", "Jumlah"]
    bar = px.bar(dist, x="Bintang", y="Jumlah", text="Jumlah",
                 color_discrete_sequence=[PALETTE["amber"]])
    bar.update_xaxes(type="category")
    style_fig(bar, height=420, title="Distribusi Rating Bintang")

    h = (f.groupby(["purchase_day", "purchase_hour"]).size().rename("n").reset_index()
           .pivot(index="purchase_day", columns="purchase_hour", values="n")
           .reindex(index=DAY_ORDER, columns=range(24)).fillna(0))
    heat = go.Figure(go.Heatmap(z=h.values, x=[f"{i:02d}" for i in range(24)], y=DAY_ORDER,
                                colorscale="Blues", colorbar=dict(title="Order"),
                                hovertemplate="%{y} jam %{x}:00<br>%{z} order<extra></extra>"))
    style_fig(heat, height=420, title="Pola Pembelian: Hari vs Jam")
    heat.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="Jam")
    return kpis, grouped, bar, heat
