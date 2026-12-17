import pandas as pd
import json
from pathlib import Path
from ingestion import ingest_sales

base = Path(__file__).resolve().parent.parent


def clean_sales(df):

    missing = df[df["Customer ID"].isnull()].copy()
    missing["reason"] = "Missing Customer ID"

    df = df.dropna(subset=["Customer ID"]).copy()

    df["Description"] = df["Description"].fillna("Unknown")
    df["Customer ID"] = df["Customer ID"].astype(int)

    duplicates = df[df.duplicated()].copy()
    duplicates["reason"] = "Duplicate Row"

    df = df.drop_duplicates()

    invalid = df[df["Price"] <= 0].copy()
    invalid["reason"] = "Invalid Price"

    df = df[df["Price"] > 0].copy()

    quarantine = pd.concat([missing, duplicates, invalid])

    df.columns = [
        "invoice",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "price",
        "customer_id",
        "country"
    ]

    df["invoice"] = df["invoice"].astype("string")
    df["stock_code"] = df["stock_code"].astype("string")
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])

    df["description"] = df["description"].str.strip().str.upper()
    df["country"] = df["country"].str.strip().str.title()
    df["stock_code"] = df["stock_code"].str.strip()
    df["invoice"] = df["invoice"].str.strip()

    df = df.reset_index(drop=True)

    print("Clean Data:", len(df))
    print("Rejected Data:", len(quarantine))

    return df, quarantine


def clean_currency():

    with open(base / "data/Bronze/exchange_rates.json") as file:
        data = json.load(file)

    currency = pd.DataFrame(data["rates"]).T
    currency = currency.reset_index()

    currency = currency.rename(columns={
        "index": "date",
        "EUR": "eur_rate",
        "USD": "usd_rate"
    })

    currency["date"] = pd.to_datetime(currency["date"])

    all_dates = pd.date_range(
        start=data["start_date"],
        end=data["end_date"]
    )

    dates = pd.DataFrame({"date": all_dates})

    currency = pd.merge(dates, currency, on="date", how="left")

    currency = currency.ffill()

    print("Currency Days:", len(currency))

    return currency


def save_data(sales, currency, quarantine):

    sales.to_parquet(
        base / "data/Silver/sales_cleaned.parquet",
        index=False
    )

    currency.to_parquet(
        base / "data/Silver/currency_cleaned.parquet",
        index=False
    )

    quarantine.to_csv(
        base / "data/quarantine/rejected_sales.csv",
        index=False
    )

    report = quarantine["reason"].value_counts().reset_index()

    report.columns = ["Rule", "Rejected Rows"]

    report.to_csv(
        base / "reports/rejection_report.csv",
        index=False
    )

    print(report)
    print("Data Saved Successfully")


if __name__ == "__main__":

    df = ingest_sales()

    sales, quarantine = clean_sales(df)

    currency = clean_currency()

    save_data(sales, currency, quarantine)