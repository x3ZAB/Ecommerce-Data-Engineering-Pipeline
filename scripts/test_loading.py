import pandas as pd
from sqlalchemy import text
from loading import engine, load_sales, base


df = pd.read_parquet(
    base / "data/gold/sales_gold.parquet"
)

first_batch = df.iloc[:10000]

with engine.begin() as conn:

    conn.execute(text("""
        CREATE TEMP TABLE fact_sales
        ON COMMIT DROP AS
        SELECT * FROM public.fact_sales
        WHERE FALSE
    """))

    query = text("SELECT COUNT(*) FROM fact_sales")

    print("First Load")

    load_sales(first_batch, conn)

    first = conn.execute(query).scalar()

    print("Rows:", first)

    print("\nIncremental Load")

    load_sales(df, conn)

    second = conn.execute(query).scalar()

    print("Rows:", second)
    print("New Rows:", second - first)

    print("\nThird Load")

    load_sales(df, conn)

    third = conn.execute(query).scalar()

    print("Rows:", third)

    if first == 10000 and second == len(df) and third == second:
        print("Incremental Test Passed")
        print("Idempotency Test Passed")
    else:
        raise ValueError("Test Failed")