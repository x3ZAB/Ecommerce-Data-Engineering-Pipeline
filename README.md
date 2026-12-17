# E-Commerce Sales & Currency Exchange Rates

An end-to-end Data Engineering project that collects, cleans,
transforms and loads e-commerce sales and currency exchange
rates into a PostgreSQL Data Warehouse.

## Team Members

| Student Name | Student ID |
|---|---|
| أحمد محمود أحمد | 2024016017 |
| أحمد أبو خنجر | 2024022535 |

**University:** Badr University in Assiut  
**School:** Artificial Intelligence & Data Management  
**Course:** Data Engineering  
**Semester:** Fall 2026

---

## 1. Project Overview

The project integrates retail transaction data with daily
currency exchange rates to analyze sales performance across
different products, customers and countries.

The pipeline processes a sample of 15,000 sales records
covering December 1–7, 2009.

It supports incremental exchange-rate ingestion, automated
data quality checks, idempotent loading and execution logging.

## 2. Technologies

| Technology | Purpose |
|---|---|
| Python | Pipeline development |
| Pandas | Data processing |
| PostgreSQL | Data warehouse |
| SQLAlchemy | Database connectivity |
| Requests | API integration |
| Parquet | Data storage |
| SQL | Business analysis |
| Git & GitHub | Version control |

## 3. Architecture

The project follows the Medallion Architecture.

![Pipeline Architecture](docs/images/Architecture_Diagram.png)

| Layer | Description |
|---|---|
| Bronze | Raw Excel and JSON data |
| Silver | Cleaned and standardized Parquet files |
| Gold | Enriched sales data ready for analysis |

## 4. Data Sources

### Online Retail II

- Source: UCI Machine Learning Repository
- Format: Excel
- Original dataset: 1,067,371 records
- Project sample: 15,000 records
- License: CC BY 4.0
- Changes: sampling, cleaning and customer ID remapping in the shared sample

[Dataset Information](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

[Download Dataset](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip)

[CC BY 4.0 License](https://creativecommons.org/licenses/by/4.0/)

### Frankfurter Exchange Rates

- Source: Frankfurter API
- Format: JSON
- Base currency: GBP
- Target currencies: USD and EUR
- Join key: Invoice date
- Usage: Subject to Frankfurter and applicable provider terms

[API Documentation and Usage Terms](https://frankfurter.dev/)

## 5. Pipeline Stages

### Ingestion

- Read sales transactions from Excel.
- Retrieve exchange rates using a REST API.
- Store raw data in the Bronze layer.
- Use a date watermark to retrieve new exchange rates.

### Cleaning

- Handle missing customer IDs.
- Remove duplicate records.
- Reject invalid prices.
- Standardize data types and text.
- Fill missing exchange-rate days using forward fill.

### Data Quality

Nine quality checks are applied before transformation.

| Quality Rule | Failed Rows |
|---|---:|
| Missing Invoice | 0 |
| Missing Customer ID | 0 |
| Missing Stock Code | 0 |
| Invalid Price | 0 |
| Invalid Quantity | 0 |
| Invalid Date | 0 |
| Duplicate Rows | 0 |
| Missing Exchange Rates | 0 |
| Duplicate Currency Dates | 0 |

### Quarantine

Rejected records are stored separately with their rejection reasons.

| Rejection Reason | Rows |
|---|---:|
| Missing Customer ID | 3,095 |
| Duplicate Row | 180 |
| Invalid Price | 2 |
| Total | 3,277 |

### Transformation

- Join sales transactions with exchange rates.
- Calculate revenue in GBP, USD and EUR.
- Identify cancelled invoices.
- Extract year, month and day.
- Save transformed data in the Gold layer.

### Loading

Load dimension tables, followed by the sales fact table
and quarantine records into PostgreSQL.

## 6. Data Warehouse

The warehouse uses a Star Schema with one fact table
and four dimension tables.

![Star Schema](docs/images/Star_Schema.png)

### Grain

Each row in the fact_sales table represents a single
product line within a sales or cancellation invoice.

| Table | Type | Rows |
|---|---|---:|
| fact_sales | Fact | 11,723 |
| dim_customer | Dimension | 496 |
| dim_product | Dimension | 2,123 |
| dim_country | Dimension | 17 |
| dim_date | Dimension | 7 |
| quarantine | Rejected Data | 3,277 |

## 7. Pipeline Automation

The pipeline executes five sequential tasks.

1. Ingestion
2. Cleaning
3. Quality Checks
4. Transformation
5. Loading

Execution stops if a quality check fails.

![Pipeline Execution](docs/images/pipeline.png)

### Execution Logging

Each task records its execution status and duration.

![Pipeline Log](docs/images/pipeline_log.png)

## 8. Testing

### Incremental Loading

The exchange-rate watermark advances from December 4
to December 7, 2009, adding one new exchange-rate day.

### Idempotency

Repeated loading prevents duplicate sales records.

The following test uses a temporary PostgreSQL table.

| Execution | Added Rows | Total Rows |
|---|---:|---:|
| First Load | 10,000 | 10,000 |
| Incremental Load | 1,723 | 11,723 |
| Third Load | 0 | 11,723 |

![Incremental and Idempotency Tests](docs/images/incremental_test.png)

## 9. Business Questions

1. What is the monthly revenue in GBP, USD and EUR?
2. What are the top 10 products by revenue?
3. Which countries generate the highest revenue?
4. What is the invoice cancellation rate?
5. Who are the top 10 customers by revenue?

### Revenue and Top Products

![Revenue and Products](docs/images/sql/revenue_products.png)

### Countries and Cancellation Rate

![Countries and Cancellation](docs/images/sql/countries_cancellation.png)

### Top Customers

![Top Customers](docs/images/sql/top_customers.png)

[View SQL Queries](sql/business_queries.sql)

## 10. Key Results

| Metric | Result |
|---|---:|
| Original Sales Records | 15,000 |
| Accepted Sales Records | 11,723 |
| Rejected Records | 3,277 |
| Revenue GBP | 236,448.93 |
| Revenue USD | 393,042.89 |
| Revenue EUR | 260,765.65 |
| Total Invoices | 644 |
| Cancelled Invoices | 95 |
| Cancellation Rate | 14.75% |
| Highest Revenue Country | United Kingdom |

All revenue results represent the selected seven-day sample.

## 11. Project Structure

```text
├── data/
│   └── sample/
├── docs/
│   └── images/
├── notebooks/
├── reports/
├── scripts/
│   ├── ingestion.py
│   ├── cleaning.py
│   ├── quality_checks.py
│   ├── transformation.py
│   ├── loading.py
│   ├── pipeline.py
│   ├── test_incremental.py
│   └── test_loading.py
├── sql/
│   ├── schema.sql
│   └── business_queries.sql
├── requirements.txt
├── .gitignore
└── README.md
```

## 12. Installation and Execution

### Prerequisites

- Python 3.11 or later
- PostgreSQL
- Git
- Internet connection for initial data ingestion

### Step 1: Clone the repository

```bash
git clone https://github.com/x3ZAB/Ecommerce-Data-Engineering-Pipeline.git
cd Ecommerce-Data-Engineering-Pipeline
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Create the PostgreSQL database

Open PostgreSQL and execute:

```sql
CREATE DATABASE ecommerce_dw;
```

### Step 5: Configure database credentials

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

Linux:

```bash
cp .env.example .env
```

Edit the .env file using your PostgreSQL credentials.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_dw
DB_USER=postgres
DB_PASSWORD=your_password
```

Never commit your .env file.

### Step 6: Run the pipeline

```bash
python scripts/pipeline.py
```

The pipeline automatically:

- Creates required directories.
- Downloads the original dataset if missing.
- Retrieves exchange rates.
- Cleans and validates data.
- Creates missing database tables.
- Loads the data warehouse.
- Generates quality reports and execution logs.

### Step 7: Run tests

```bash
python scripts/test_incremental.py
python scripts/test_loading.py
```

### Step 8: Execute business queries

Using the example PostgreSQL configuration:

```bash
psql -h localhost -p 5432 -U postgres -d ecommerce_dw -f sql/business_queries.sql
```

Adjust the connection settings to match your environment.

### Step 9: View execution logs

Linux:

```bash
cat logs/pipeline.log
```

Windows (PowerShell):

```powershell
Get-Content logs/pipeline.log
```

## 13. Sample Data

The repository contains a 100-row retail sample with
remapped customer identifiers and an exchange-rate sample.

- [Sales Sample](data/sample/sales_sample.xlsx)
- [Exchange Rates Sample](data/sample/exchange_rates_sample.json)

Raw datasets, generated data layers, local database files
and connection settings are excluded from version control.

## 14. Limitations

- The analysis covers a seven-day sample.
- Sales ingestion reads a fixed batch of 15,000 records.
- Incremental API ingestion uses a date watermark.
- Sales loading uses unique keys to prevent duplicate inserts.
- Exchange rates for non-trading days use the latest available rate.

## 15. Authors

Developed as part of the Data Engineering course
at Badr University in Assiut, Fall 2026.
