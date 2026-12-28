"""
Step 1 - download the data and load it into SQLite.

What this script does, in order:
  1. Downloads the public "Online Retail" dataset from the UCI Machine Learning
     Repository (free, no account needed) if it is not already on disk.
  2. Reads the Excel file into a pandas DataFrame.
  3. Splits it into two clean tables:
       sales          real sales lines  (no cancelled invoices, quantity > 0, price > 0)
       cancellations  cancelled lines    (invoice numbers that start with "C")
  4. Writes both tables to data/retail.db so SQL can query them.

Run it from the project root:   python scripts/01_load_data.py
"""

import os
import sqlite3
import urllib.request
import zipfile

import pandas as pd

DATA_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
RAW_DIR = "data/raw"
XLSX_PATH = os.path.join(RAW_DIR, "Online Retail.xlsx")
DB_PATH = "data/retail.db"


def download_if_needed():
    """Download and unzip the dataset the first time the script runs."""
    os.makedirs(RAW_DIR, exist_ok=True)
    if os.path.exists(XLSX_PATH):
        print(f"Data already on disk: {XLSX_PATH}")
        return

    zip_path = os.path.join(RAW_DIR, "online_retail.zip")
    print(f"Downloading {DATA_URL} ...")
    urllib.request.urlretrieve(DATA_URL, zip_path)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(RAW_DIR)
    print(f"Unzipped to {RAW_DIR}")


def load_and_clean():
    """Read the Excel file and split it into sales and cancellations."""
    print("Reading the Excel file (about 540k rows, takes ~30 seconds) ...")
    df = pd.read_excel(XLSX_PATH)

    # Column names in the raw file have spaces; make them easier to type in SQL.
    df = df.rename(columns={
        "InvoiceNo": "invoice_no",
        "StockCode": "stock_code",
        "Description": "description",
        "Quantity": "quantity",
        "InvoiceDate": "invoice_date",
        "UnitPrice": "unit_price",
        "CustomerID": "customer_id",
        "Country": "country",
    })

    before = len(df)
    df = df.drop_duplicates()
    print(f"Dropped {before - len(df)} exact duplicate rows")

    # Invoice numbers that start with "C" are cancellations, not sales.
    is_cancel = df["invoice_no"].astype(str).str.startswith("C")
    cancellations = df[is_cancel].copy()

    # Real sales: not a cancellation, positive quantity, positive price.
    sales = df[~is_cancel & (df["quantity"] > 0) & (df["unit_price"] > 0)].copy()

    # Revenue for one line = quantity x unit price.
    sales["revenue"] = (sales["quantity"] * sales["unit_price"]).round(2)
    cancellations["revenue"] = (cancellations["quantity"] * cancellations["unit_price"]).round(2)

    # CustomerID arrives as a float (e.g. 17850.0) with blanks for guest orders.
    for frame in (sales, cancellations):
        frame["customer_id"] = frame["customer_id"].astype("Int64")
        frame["invoice_date"] = frame["invoice_date"].dt.strftime("%Y-%m-%d %H:%M:%S")

    print(f"Sales rows: {len(sales):,}   Cancellation rows: {len(cancellations):,}")
    print(f"Sales revenue: {sales['revenue'].sum():,.2f}")
    return sales, cancellations


def write_sqlite(sales, cancellations):
    """Replace data/retail.db with fresh copies of both tables."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    sales.to_sql("sales", con, index=False)
    cancellations.to_sql("cancellations", con, index=False)
    con.execute("CREATE INDEX idx_sales_date ON sales(invoice_date)")
    con.execute("CREATE INDEX idx_sales_customer ON sales(customer_id)")
    con.commit()
    con.close()
    print(f"Wrote {DB_PATH}")


if __name__ == "__main__":
    download_if_needed()
    sales, cancellations = load_and_clean()
    write_sqlite(sales, cancellations)
