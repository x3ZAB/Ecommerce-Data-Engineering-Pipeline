import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent


def check_quality(sales, currency):

    checks = {
        "Missing Invoice": sales["invoice"].isnull().sum(),
        "Missing Customer ID": sales["customer_id"].isnull().sum(),
        "Missing Stock Code": sales["stock_code"].isnull().sum(),
        "Invalid Price": (sales["price"] <= 0).sum(),
        "Invalid Quantity": (sales["quantity"] == 0).sum(),
        "Invalid Date": sales["invoice_date"].isnull().sum(),
        "Duplicate Rows": sales.duplicated().sum(),
        "Missing Exchange Rates": currency[["eur_rate", "usd_rate"]].isnull().any(axis=1).sum(),
        "Duplicate Currency Dates": currency["date"].duplicated().sum()
    }

    report = pd.DataFrame({
        "Rule": checks.keys(),
        "Failed Rows": checks.values()
    })

    print(report)

    report.to_csv(
        base / "reports/quality_report.csv",
        index=False
    )

    if report["Failed Rows"].sum() == 0:
        print("All Quality Checks Passed")
    else:
        print("Quality Checks Failed")

    return report


if __name__ == "__main__":

    sales = pd.read_parquet(
        base / "data/Silver/sales_cleaned.parquet"
    )

    currency = pd.read_parquet(
        base / "data/Silver/currency_cleaned.parquet"
    )

    check_quality(sales, currency)