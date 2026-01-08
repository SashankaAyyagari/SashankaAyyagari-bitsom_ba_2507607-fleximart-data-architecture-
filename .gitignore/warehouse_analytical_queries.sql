-- Analytical Queries for FlexiMart Data Warehouse

-- 1. Monthly Sales Summary
SELECT 
    d.year, d.month, d.month_name, SUM(f.total_amount) AS monthly_sales, SUM(f.quantity_sold) AS monthly_quantity
FROM 
    fact_sales f
JOIN 
    dim_date d ON f.date_key = d.date_key
GROUP BY 
    d.year, d.month, d.month_name
ORDER BY 
    d.year, d.month;

-- 2. Top-Selling Products
SELECT 
    p.product_name, p.category, SUM(f.quantity_sold) AS total_quantity, SUM(f.total_amount) AS total_sales
FROM 
    fact_sales f
JOIN 
    dim_product p ON f.product_key = p.product_key
GROUP BY 
    p.product_name, p.category
ORDER BY 
    total_sales DESC
LIMIT 5;

-- 3. Customer Segmentation
SELECT 
    c.customer_segment, COUNT(DISTINCT c.customer_key) AS num_customers, SUM(f.total_amount) AS segment_sales
FROM 
    fact_sales f
JOIN 
    dim_customer c ON f.customer_key = c.customer_key
GROUP BY 
    c.customer_segment
ORDER BY 
    segment_sales DESC;

-- 4. Weekend vs Weekday Sales
SELECT 
    d.is_weekend, SUM(f.total_amount) AS total_sales, SUM(f.quantity_sold) AS total_quantity
FROM 
    fact_sales f
JOIN 
    dim_date d ON f.date_key = d.date_key
GROUP BY 
    d.is_weekend;

-- 5. Category Revenue Breakdown
SELECT 
    p.category, SUM(f.total_amount) AS category_revenue, SUM(f.quantity_sold) AS category_quantity
FROM 
    fact_sales f
JOIN 
    dim_product p ON f.product_key = p.product_key
GROUP BY 
    p.category
ORDER BY 
    category_revenue DESC;
