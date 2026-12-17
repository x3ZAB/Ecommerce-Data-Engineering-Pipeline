import pandas as pd
import os
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

base = Path(__file__).resolve().parent.parent

load_dotenv(base / ".env")

engine = create_engine(
    "postgresql+psycopg2://",
    connect_args={
        "host": os.getenv("DB_HOST"),
        "port": int(os.getenv("DB_PORT")),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD")
    }
)


def create_tables():

    with open(base / "sql/schema.sql", encoding="utf-8") as file:
        sql = file.read()

    with engine.begin() as conn:
        conn.exec_driver_sql(sql)

    print("Tables Created Successfully")

def load_dimensions(df, conn):

    customers = df[["customer_id"]].drop_duplicates()

    query = text("""
        INSERT INTO dim_customer (customer_id)
        VALUES (:customer_id)
        ON CONFLICT DO NOTHING
    """)

    conn.execute(query, customers.to_dict("records"))

    products = df.groupby("stock_code")["description"].agg(
        lambda x: x.mode()[0]
    ).reset_index()

    query = text("""
        INSERT INTO dim_product (stock_code, description)
        VALUES (:stock_code, :description)
        ON CONFLICT (stock_code)
        DO UPDATE SET description = EXCLUDED.description
    """)

    conn.execute(query, products.to_dict("records"))

    countries = df[["country"]].drop_duplicates()

    query = text("""
        INSERT INTO dim_country (country_name)
        VALUES (:country)
        ON CONFLICT DO NOTHING
    """)

    conn.execute(query, countries.to_dict("records"))

    dates = pd.DataFrame({
        "full_date": pd.date_range(
            df["date"].min(),
            df["date"].max()
        )
    })

    dates["year"] = dates["full_date"].dt.year
    dates["month"] = dates["full_date"].dt.month
    dates["day"] = dates["full_date"].dt.day

    query = text("""
        INSERT INTO dim_date (full_date, year, month, day)
        VALUES (:full_date, :year, :month, :day)
        ON CONFLICT DO NOTHING
    """)

    conn.execute(query, dates.to_dict("records"))

    print("Dimensions Loaded Successfully")


def load_sales(df, conn):

    countries = pd.read_sql(
        text("SELECT country_id, country_name FROM dim_country"),
        conn
    )

    sales = pd.merge(
        df,
        countries,
        left_on="country",
        right_on="country_name",
        how="left",
        validate="many_to_one"
    )

    if sales["country_id"].isnull().any():
        raise ValueError("Missing Country ID")

    sales["full_date"] = sales["date"].dt.date

    query = text("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_sales
        ON fact_sales (
            invoice,
            stock_code,
            customer_id,
            country_id,
            invoice_date,
            quantity,
            price
        )
    """)

    conn.execute(query)

    query = text("""
        INSERT INTO fact_sales (
            invoice, stock_code, customer_id, country_id,
            full_date, invoice_date, quantity, price,
            eur_rate, usd_rate, total_gbp, total_usd,
            total_eur, is_cancelled
        )
        VALUES (
            :invoice, :stock_code, :customer_id, :country_id,
            :full_date, :invoice_date, :quantity, :price,
            :eur_rate, :usd_rate, :total_gbp, :total_usd,
            :total_eur, :is_cancelled
        )
        ON CONFLICT DO NOTHING
    """)

    conn.execute(query, sales.to_dict("records"))

    print("Fact Sales Loaded Successfully")


def load_quarantine(conn):

    df = pd.read_csv(
        base / "data/quarantine/rejected_sales.csv",
        dtype={"Invoice": "string", "StockCode": "string"}
    )

    df.columns = [
        "invoice",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "price",
        "customer_id",
        "country",
        "reason"
    ]

    df["invoice_date"] = pd.to_datetime(df["invoice_date"])

    df["customer_id"] = df["customer_id"].astype("Int64")

    conn.execute(text("""
        CREATE TEMP TABLE temp_quarantine
        ON COMMIT DROP AS
        SELECT invoice, stock_code, description, quantity,
               invoice_date, price, customer_id, country, reason
        FROM quarantine
        WHERE FALSE
    """))

    df.to_sql(
        "temp_quarantine",
        conn,
        if_exists="append",
        index=False
    )

    conn.execute(text("""
        INSERT INTO quarantine (
            invoice, stock_code, description, quantity,
            invoice_date, price, customer_id, country, reason
        )

        SELECT * FROM temp_quarantine

        EXCEPT ALL

        SELECT invoice, stock_code, description, quantity,
               invoice_date, price, customer_id, country, reason
        FROM quarantine
    """))

    print("Quarantine Loaded Successfully")


def show_counts(conn):

    query = """
        SELECT 'Customers' AS table_name, COUNT(*) AS total
        FROM dim_customer

        UNION ALL
        SELECT 'Products', COUNT(*) FROM dim_product

        UNION ALL
        SELECT 'Countries', COUNT(*) FROM dim_country

        UNION ALL
        SELECT 'Dates', COUNT(*) FROM dim_date

        UNION ALL
        SELECT 'Sales', COUNT(*) FROM fact_sales

        UNION ALL
        SELECT 'Quarantine', COUNT(*) FROM quarantine
    """

    result = pd.read_sql(text(query), conn)

    print(result)


def load_data(df):

    create_tables()

    with engine.begin() as conn:

        load_dimensions(df, conn)

        load_sales(df, conn)

        load_quarantine(conn)

        show_counts(conn)

    print("Loading Completed Successfully")

if __name__ == "__main__":

    df = pd.read_parquet(
        base / "data/gold/sales_gold.parquet"
    )

    load_data(df)