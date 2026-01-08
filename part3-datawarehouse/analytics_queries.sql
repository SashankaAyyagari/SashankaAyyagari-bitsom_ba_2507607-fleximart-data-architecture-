-- Analytics Queries for FlexiMart Data Warehouse

-- Query 1: Monthly Sales Drill-Down
-- Business Scenario: The CEO wants to see sales performance broken down by time periods. Start with yearly total, then quarterly, then monthly sales for 2024.
-- Demonstrates: Drill-down from Year to Quarter to Month

-- Yearly Sales Total (2024)
SELECT year, SUM(total_amount) AS yearly_sales
FROM dim_date d
JOIN fact_sales f ON d.date_key = f.date_key
WHERE year = 2024
GROUP BY year;

-- Quarterly Sales (2024)
SELECT year, quarter, SUM(total_amount) AS quarterly_sales
FROM dim_date d
JOIN fact_sales f ON d.date_key = f.date_key
WHERE year = 2024
GROUP BY year, quarter
ORDER BY year, quarter;

-- Monthly Sales (2024)
SELECT year, month, month_name, SUM(total_amount) AS monthly_sales
FROM dim_date d
JOIN fact_sales f ON d.date_key = f.date_key
WHERE year = 2024
GROUP BY year, month, month_name
ORDER BY year, month;

-- Query 1b: Drill-Down with Quantity (Year, Quarter, Month, Total Sales, Total Quantity)
SELECT
    d.year,
    d.quarter,
    d.month_name,
    SUM(f.total_amount) AS total_sales,
    SUM(f.quantity_sold) AS total_quantity
FROM dim_date d
JOIN fact_sales f ON d.date_key = f.date_key
WHERE d.year = 2024
GROUP BY d.year, d.quarter, d.month, d.month_name
ORDER BY d.year, d.quarter, d.month;

-- Query 2: Top 10 Products by Revenue
-- Business Scenario: The product manager needs to identify top-performing products. Show the top 10 products by revenue, along with their category, total units sold, and revenue contribution percentage.
-- Includes: Revenue percentage calculation

SELECT
    p.product_name,
    p.category,
    SUM(f.quantity_sold) AS units_sold,
    SUM(f.total_amount) AS revenue,
    ROUND(SUM(f.total_amount) * 100.0 / (SELECT SUM(total_amount) FROM fact_sales), 2) AS revenue_percentage
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- Query 3: Customer Segmentation
-- Business Scenario: Marketing wants to target high-value customers. Segment customers into 'High Value' (>₹50,000 spent), 'Medium Value' (₹20,000-₹50,000), and 'Low Value' (<₹20,000). Show count of customers and total revenue in each segment.
-- Segments: High/Medium/Low value customers

SELECT
    CASE
        WHEN total_spent > 50000 THEN 'High Value'
        WHEN total_spent BETWEEN 20000 AND 50000 THEN 'Medium Value'
        ELSE 'Low Value'
    END AS customer_segment,
    COUNT(*) AS customer_count,
    SUM(total_spent) AS total_revenue,
    ROUND(AVG(total_spent), 2) AS avg_revenue
FROM (
    SELECT c.customer_key, SUM(f.total_amount) AS total_spent
    FROM dim_customer c
    JOIN fact_sales f ON c.customer_key = f.customer_key
    GROUP BY c.customer_key
) t
GROUP BY customer_segment
ORDER BY FIELD(customer_segment, 'High Value', 'Medium Value', 'Low Value');
