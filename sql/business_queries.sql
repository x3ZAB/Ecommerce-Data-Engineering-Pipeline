-- Q1: Monthly Revenue

SELECT year, month,
       SUM(total_gbp) AS GBP,
       SUM(total_usd) AS USD,
       SUM(total_eur) AS EUR
FROM fact_sales
INNER JOIN dim_date
ON fact_sales.full_date = dim_date.full_date
GROUP BY year, month;


-- Q2: Top 10 Products by Revenue

SELECT dim_product.stock_code, description,
       SUM(total_gbp) AS revenue
FROM fact_sales
INNER JOIN dim_product
ON fact_sales.stock_code = dim_product.stock_code
GROUP BY dim_product.stock_code, description
ORDER BY revenue DESC
LIMIT 10;


-- Q3: Revenue by Country

SELECT country_name,
       SUM(total_gbp) AS revenue
FROM fact_sales
INNER JOIN dim_country
ON fact_sales.country_id = dim_country.country_id
GROUP BY country_name
ORDER BY revenue DESC;


-- Q4: Cancellation Rate

SELECT COUNT(DISTINCT invoice) AS total_invoices,
       COUNT(DISTINCT CASE WHEN is_cancelled = TRUE
       THEN invoice END) AS cancelled_invoices,
       COUNT(DISTINCT CASE WHEN is_cancelled = TRUE
       THEN invoice END) * 100.0 /
       COUNT(DISTINCT invoice) AS cancellation_rate
FROM fact_sales;


-- Q5: Top 10 Customers by Revenue

SELECT customer_id,
       SUM(total_gbp) AS revenue
FROM fact_sales
GROUP BY customer_id
ORDER BY revenue DESC
LIMIT 10;