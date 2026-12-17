CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id INT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS dim_product (
    stock_code VARCHAR(50) PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_country (
    country_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_date (
    full_date DATE PRIMARY KEY,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL
);




CREATE TABLE IF NOT EXISTS fact_sales (
    sale_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    invoice VARCHAR(50) NOT NULL,
    stock_code VARCHAR(50) NOT NULL,
    customer_id INT NOT NULL,
    country_id INT NOT NULL,
    full_date DATE NOT NULL,
    invoice_date TIMESTAMP NOT NULL,

    quantity INT NOT NULL,
    price NUMERIC(12,4) NOT NULL,

    eur_rate NUMERIC(12,6) NOT NULL,
    usd_rate NUMERIC(12,6) NOT NULL,

    total_gbp NUMERIC(20,8) NOT NULL,
    total_usd NUMERIC(20,8) NOT NULL,
    total_eur NUMERIC(20,8) NOT NULL,

    is_cancelled BOOLEAN NOT NULL,

    FOREIGN KEY (stock_code)
        REFERENCES dim_product(stock_code),

    FOREIGN KEY (customer_id)
        REFERENCES dim_customer(customer_id),

    FOREIGN KEY (country_id)
        REFERENCES dim_country(country_id),

    FOREIGN KEY (full_date)
        REFERENCES dim_date(full_date),

    CHECK (price > 0),
    CHECK (quantity <> 0),
    CHECK (eur_rate > 0),
    CHECK (usd_rate > 0)
);



CREATE TABLE IF NOT EXISTS quarantine (
    rejection_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    invoice VARCHAR(50),
    stock_code VARCHAR(50),
    description TEXT,
    quantity INT,
    invoice_date TIMESTAMP,
    price NUMERIC(12,4),
    customer_id INT,
    country VARCHAR(100),
    reason TEXT NOT NULL
);