# Olist Commerce Intelligence Dashboard

Dashboard analitik e-commerce Brazil berbasis **Streamlit + Plotly**.

## Fitur
- **Overview Peta**: sebaran order/seller, rata-rata hari kirim, dan keterlambatan per state.
- **Sales Performance**: revenue, jumlah pesanan, AOV, kategori teratas, metode pembayaran.
- **Logistics**: on-time delivery, durasi pengiriman, freight cost, berat vs ongkir.
- **Customer Satisfaction**: review score, dampak keterlambatan, distribusi rating, heatmap jam beli.

## Struktur
```text
.
├── app.py                  # Entry point Streamlit
├── streamlit_app.py        # Entry point (alias deploy)
├── utils/
│   └── data.py             # Load data, filter, KPI, chart builders
├── clean_data/             # Data parquet hasil prepare
├── .streamlit/config.toml  # Tema Streamlit
├── requirements.txt
└── prepare_data.py         # Script persiapan data (opsional)
```

## Jalankan Lokal
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy
- **Streamlit Community Cloud**: pilih repo, branch `main`, main file `streamlit_app.py`.
- Data yang dipakai aplikasi: `clean_data/orders_master.parquet` dan `clean_data/seller_map.parquet`.
