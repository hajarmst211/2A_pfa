# créer ce script : import_olist_sqlite.py
import pandas as pd
from sqlalchemy import create_engine
import os

engine = create_engine("sqlite:///olist.db")

csv_folder = "data/"  # mets tes 9 CSV ici

csv_tables = {
    "olist_orders_dataset.csv": "orders",
    "olist_customers_dataset.csv": "customers",
    "olist_order_items_dataset.csv": "order_items",
    "olist_products_dataset.csv": "products",
    "olist_order_payments_dataset.csv": "payments",
    "olist_order_reviews_dataset.csv": "reviews",
    "olist_sellers_dataset.csv": "sellers",
    "olist_geolocation_dataset.csv": "geolocation",
    "product_category_name_translation.csv": "category_translation"
}

for filename, table_name in csv_tables.items():
    path = os.path.join(csv_folder, filename)
    if os.path.exists(path):
        df = pd.read_csv(path)
        df.to_sql(table_name, engine, if_exists="replace", index=False)
        print(f"✅ {table_name} importé ({len(df)} lignes)")
    else:
        print(f"❌ Fichier manquant : {filename}")

print("Done — olist.db créé")