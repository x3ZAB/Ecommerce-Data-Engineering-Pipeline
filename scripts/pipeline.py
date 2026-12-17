import time
from pathlib import Path

from ingestion import ingest_sales, ingest_currency
from cleaning import clean_sales, clean_currency, save_data
from quality_checks import check_quality
from transformation import transform_data
from loading import load_data

base = Path(__file__).resolve().parent.parent
folders = [
    "data/Bronze",
    "data/Silver",
    "data/gold",
    "data/quarantine",
    "logs",
    "reports"
]

for folder in folders:
    (base / folder).mkdir(parents=True, exist_ok=True)


def log(name, start, status):

    duration = round(time.time() - start, 2)

    message = f"{name} - {status} - {duration} seconds"

    print(message)

    with open(base / "logs/pipeline.log", "a") as file:
        file.write(message + "\n")


def run_pipeline():

    total = time.time()

    try:
        step = "Ingestion"
        start = time.time()

        raw = ingest_sales()
        ingest_currency(raw)

        log(step, start, "Success")

        step = "Cleaning"
        start = time.time()

        sales, quarantine = clean_sales(raw)
        currency = clean_currency()
        save_data(sales, currency, quarantine)

        log(step, start, "Success")

        step = "Quality Checks"
        start = time.time()

        report = check_quality(sales, currency)

        if report["Failed Rows"].sum() > 0:
            raise ValueError("Quality Failed")

        log(step, start, "Success")

        step = "Transformation"
        start = time.time()

        gold = transform_data(sales, currency)

        log(step, start, "Success")

        step = "Loading"
        start = time.time()

        load_data(gold)

        log(step, start, "Success")

        log("Pipeline", total, "Success")

    except Exception as error:
        log(step, start, "Failed")
        print(error)
        raise


if __name__ == "__main__":
    run_pipeline()