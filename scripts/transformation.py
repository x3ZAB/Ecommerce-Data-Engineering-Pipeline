import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent


def transform_data(sales, currency):

    sales["date"] = sales["invoice_date"].dt.normalize()

    df = pd.merge(
        sales,
        currency,
        on="date",
        how="left",
        validate="many_to_one"
    )

    df["total_gbp"] = df["quantity"] * df["price"]

    df["total_usd"] = df["total_gbp"] * df["usd_rate"]

    df["total_eur"] = df["total_gbp"] * df["eur_rate"]

    df["is_cancelled"] = df["invoice"].str.startswith("C")

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Missing Values:", df.isnull().sum().sum())
    print("Duplicates:", df.duplicated().sum())

    print("Total GBP:", round(df["total_gbp"].sum(), 2))
    print("Total USD:", round(df["total_usd"].sum(), 2))
    print("Total EUR:", round(df["total_eur"].sum(), 2))

    df.to_parquet(
        base / "data/gold/sales_gold.parquet",
        index=False
    )

    print("Transformation Completed Successfully")

    return df


if __name__ == "__main__":

    sales = pd.read_parquet(
        base / "data/Silver/sales_cleaned.parquet"
    )

    currency = pd.read_parquet(
        base / "data/Silver/currency_cleaned.parquet"
    )

    transform_data(sales, currency)