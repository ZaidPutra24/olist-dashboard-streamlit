"""
prepare_data.py
===============
Preprocessing & penggabungan 9 file CSV Olist -> file .parquet bersih di clean_data/.

Output:
    clean_data/orders_master.parquet  (1 baris = 1 order)
    clean_data/seller_map.parquet     (1 baris = 1 seller + koordinat)

Jalankan:
    python prepare_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path("raw_data")
CLEAN_DIR = Path("clean_data")

# Batas koordinat Brasil
LAT_MIN, LAT_MAX = -33.75, 5.27
LNG_MIN, LNG_MAX = -73.99, -34.79

# Terjemahan manual untuk 2 kategori yang tidak ada di file translation
MANUAL_TRANSLATION = {
    "pc_gamer": "pc_gamer",
    "portateis_cozinha_e_preparadores_de_alimentos": "kitchen_portable_appliances",
}


def read_csv(name: str, **kwargs) -> pd.DataFrame:
    path = RAW_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    return pd.read_csv(path, encoding="utf-8-sig", **kwargs)


# --------------------------------------------------------------------------- #
# 1. Geolokasi
# --------------------------------------------------------------------------- #
def build_geolocation() -> pd.DataFrame:
    geo = read_csv("olist_geolocation_dataset.csv")
    n_raw = len(geo)

    in_brazil = geo["geolocation_lat"].between(LAT_MIN, LAT_MAX) & geo[
        "geolocation_lng"
    ].between(LNG_MIN, LNG_MAX)
    geo = geo[in_brazil]
    print(f"[geo] {n_raw:,} baris -> {len(geo):,} setelah filter Brasil "
          f"({n_raw - len(geo)} outlier dibuang)")

    geo = (
        geo.groupby("geolocation_zip_code_prefix", as_index=False)
        .agg(lat=("geolocation_lat", "median"), lng=("geolocation_lng", "median"))
    )
    print(f"[geo] {len(geo):,} zip prefix unik (1-to-1)")
    return geo


# --------------------------------------------------------------------------- #
# 2. Produk + terjemahan kategori
# --------------------------------------------------------------------------- #
def build_products() -> pd.DataFrame:
    products = read_csv("olist_products_dataset.csv")
    trans = read_csv("product_category_name_translation.csv")

    mapping = dict(
        zip(trans["product_category_name"], trans["product_category_name_english"])
    )
    mapping.update(MANUAL_TRANSLATION)

    products["category_en"] = (
        products["product_category_name"].map(mapping).fillna("unknown")
    )
    return products[["product_id", "category_en", "product_weight_g"]]


# --------------------------------------------------------------------------- #
# 3. Agregasi per order_id (anti-duplikasi)
# --------------------------------------------------------------------------- #
def aggregate_payments() -> pd.DataFrame:
    pay = read_csv("olist_order_payments_dataset.csv")
    pay = pay[pay["payment_type"] != "not_defined"]

    total = pay.groupby("order_id", as_index=False).agg(
        payment_value=("payment_value", "sum")
    )
    # metode pembayaran utama = metode dengan nilai terbesar per order
    main_type = (
        pay.sort_values(["order_id", "payment_value"], ascending=[True, False])
        .drop_duplicates("order_id")[["order_id", "payment_type"]]
    )
    return total.merge(main_type, on="order_id", how="left")


def aggregate_reviews() -> pd.DataFrame:
    rev = read_csv("olist_order_reviews_dataset.csv")
    return rev.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean")
    )


def aggregate_items(products: pd.DataFrame) -> pd.DataFrame:
    items = read_csv("olist_order_items_dataset.csv").merge(
        products, on="product_id", how="left"
    )
    items["category_en"] = items["category_en"].fillna("unknown")

    agg = items.groupby("order_id", as_index=False).agg(
        revenue=("price", "sum"),
        freight_value=("freight_value", "sum"),
        n_items=("order_item_id", "count"),
        weight_g=("product_weight_g", lambda s: s.sum(min_count=1)),
    )

    # kategori utama = kategori dengan total harga terbesar di order tsb
    main_cat = (
        items.groupby(["order_id", "category_en"], as_index=False)["price"].sum()
        .sort_values(["order_id", "price"], ascending=[True, False])
        .drop_duplicates("order_id")[["order_id", "category_en"]]
        .rename(columns={"category_en": "main_category"})
    )
    return agg.merge(main_cat, on="order_id", how="left")


# --------------------------------------------------------------------------- #
# 4. Master table
# --------------------------------------------------------------------------- #
def build_orders_master(geo: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    date_cols = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    orders = read_csv("olist_orders_dataset.csv", parse_dates=date_cols)
    customers = read_csv("olist_customers_dataset.csv")

    df = (
        orders.merge(customers, on="customer_id", how="left")
        .merge(aggregate_items(products), on="order_id", how="left")
        .merge(aggregate_payments(), on="order_id", how="left")
        .merge(aggregate_reviews(), on="order_id", how="left")
        .merge(geo, left_on="customer_zip_code_prefix",
               right_on="geolocation_zip_code_prefix", how="left")
        .drop(columns=["geolocation_zip_code_prefix"])
    )

    # order tanpa item (mis. canceled/unavailable) -> nilai 0 / unknown
    df["revenue"] = df["revenue"].fillna(0.0)
    df["freight_value"] = df["freight_value"].fillna(0.0)
    df["n_items"] = df["n_items"].fillna(0).astype(int)
    df["main_category"] = df["main_category"].fillna("unknown")
    df["payment_type"] = df["payment_type"].fillna("unknown")

    # Feature engineering
    delivered = df["order_delivered_customer_date"]
    purchase = df["order_purchase_timestamp"]
    df["delivery_days"] = (delivered - purchase).dt.total_seconds() / 86400
    df["is_late"] = delivered > df["order_estimated_delivery_date"]  # False jika NaT
    df["purchase_month"] = purchase.dt.to_period("M").astype(str)
    df["purchase_day"] = purchase.dt.day_name()
    df["purchase_hour"] = purchase.dt.hour

    print(f"[orders] {len(df):,} baris (unik order_id: {df['order_id'].nunique():,})")
    assert df["order_id"].is_unique, "Join menghasilkan duplikasi order_id!"
    return df


# --------------------------------------------------------------------------- #
# 5. Seller map
# --------------------------------------------------------------------------- #
def build_seller_map(geo: pd.DataFrame) -> pd.DataFrame:
    sellers = read_csv("olist_sellers_dataset.csv")
    sm = sellers.merge(
        geo, left_on="seller_zip_code_prefix",
        right_on="geolocation_zip_code_prefix", how="left",
    ).drop(columns=["geolocation_zip_code_prefix"])
    print(f"[sellers] {len(sm):,} seller, {sm['lat'].notna().sum():,} punya koordinat")
    return sm


def main() -> None:
    CLEAN_DIR.mkdir(exist_ok=True)
    geo = build_geolocation()
    products = build_products()

    master = build_orders_master(geo, products)
    master.to_parquet(CLEAN_DIR / "orders_master.parquet", index=False)

    seller_map = build_seller_map(geo)
    seller_map.to_parquet(CLEAN_DIR / "seller_map.parquet", index=False)
    print(f"Selesai. File tersimpan di '{CLEAN_DIR}/'.")


if __name__ == "__main__":
    main()
