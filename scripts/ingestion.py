import zipfile
import io
import pandas as pd
import requests
import json
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

bronze = BASE_DIR / "data" / "Bronze"


def ingest_sales():

    bronze.mkdir(parents=True, exist_ok=True)

    file = bronze / "online_retail_II.xlsx"

    if not file.exists():

        print("Downloading Dataset...")

        url = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"

        response = requests.get(url, timeout=180)
        response.raise_for_status()

        with zipfile.ZipFile(io.BytesIO(response.content)) as zip_file:

            for name in zip_file.namelist():

                if name.lower().endswith(".xlsx"):
                    file.write_bytes(zip_file.read(name))
                    break

        print("Dataset Downloaded Successfully")

    df = pd.read_excel(file, nrows=15000)

    print("Sales Rows:", len(df))

    return df


def ingest_currency(df, file_path=None):

    if file_path is None:
        file_path = bronze / "exchange_rates.json"

    start_date = df["InvoiceDate"].min().date()
    end_date = df["InvoiceDate"].max().date()

    rates = {}

    if file_path.exists():

        with open(file_path, "r") as file:
            old_data = json.load(file)

        rates = old_data["rates"]

        watermark = pd.to_datetime(old_data["end_date"]).date()

        print("Watermark:", watermark)

        start_date = watermark + timedelta(days=1)

        if start_date > end_date:
            print("No new data")
            return old_data

    url = f"https://api.frankfurter.dev/v1/{start_date}..{end_date}"

    params = {
        "base": "GBP",
        "symbols": "USD,EUR"
    }

    response = requests.get(url, params=params, timeout=30)

    response.raise_for_status()

    new_data = response.json()

    new_rates = new_data["rates"]

    old_count = len(rates)

    rates.update(new_rates)

    data = {
        "base": "GBP",
        "start_date": str(df["InvoiceDate"].min().date()),
        "end_date": str(end_date),
        "rates": rates
    }

    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)

    print("New Currency Days:", len(rates) - old_count)
    print("Total Currency Days:", len(rates))

    return data



if __name__ == "__main__":

    sales = ingest_sales()
    currency = ingest_currency(sales)