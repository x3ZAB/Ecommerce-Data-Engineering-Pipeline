import json
import pandas as pd
from pathlib import Path
from tempfile import TemporaryDirectory
from ingestion import ingest_sales, ingest_currency


def test_incremental():

    df = ingest_sales()

    dates = pd.to_datetime(df["InvoiceDate"])

    first_batch = df[dates < "2009-12-05"]

    with TemporaryDirectory() as temp_dir:

        test_file = Path(temp_dir) / "exchange_rates.json"

        print("First Load")

        ingest_currency(first_batch, test_file)

        with open(test_file) as file:
            first_data = json.load(file)

        old_rates = first_data["rates"]
        old_dates = set(old_rates)

        print("Watermark:", first_data["end_date"])
        print("Rates Count:", len(old_dates))

        print("\nIncremental Load")

        ingest_currency(df, test_file)

        with open(test_file) as file:
            second_data = json.load(file)

        new_rates = second_data["rates"]
        all_dates = set(new_rates)

        added_dates = all_dates - old_dates

        print("New Watermark:", second_data["end_date"])
        print("Total Rates:", len(all_dates))
        print("Added Dates:", sorted(added_dates))

        assert old_dates.issubset(all_dates)

        assert len(added_dates) > 0

        assert all(
            date > first_data["end_date"]
            for date in added_dates
        )

        assert all(
            old_rates[date] == new_rates[date]
            for date in old_dates
        )

        print("\nThird Load")

        ingest_currency(df, test_file)

        with open(test_file) as file:
            third_data = json.load(file)

        assert third_data == second_data

        print("Incremental Test Passed")


if __name__ == "__main__":
    test_incremental()