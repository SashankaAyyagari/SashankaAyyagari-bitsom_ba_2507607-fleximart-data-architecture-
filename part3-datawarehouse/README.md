# Part 3: Data Warehouse (Star Schema) & Analytics

## Overview
This part implements a star schema in MySQL (`fleximart_dw`) to enable business intelligence, advanced analytics, and reporting. The warehouse is designed for fast, flexible queries and supports drill-down, product performance, and customer segmentation analysis.

## Key Files
- `star_schema_design.md`: Documentation of the star schema design, rationale, and dimension/fact table definitions.
- `warehouse_schema.sql`: DDL for the star schema, including `dim_date`, `dim_product`, `dim_customer`, and `fact_sales` tables.
- `warehouse_data.sql`: Sample data for all warehouse tables, covering a range of dates, products, customers, and sales transactions.
- `analytics_queries.sql`: Analytical SQL queries for business scenarios, including drill-down, product performance, and segmentation.

## Prerequisites
- MySQL server (for the data warehouse)

## Loading the Data Warehouse
1. Create the data warehouse database:
   ```bash
   mysql -u root -p -e "CREATE DATABASE fleximart_dw;"
   ```
2. Load the schema, sample data, and analytics queries:
   ```bash
   mysql -u root -p fleximart_dw < warehouse_schema.sql
   mysql -u root -p fleximart_dw < warehouse_data.sql
   mysql -u root -p fleximart_dw < analytics_queries.sql
   ```

## Star Schema Design
- See `star_schema_design.md` for:
  - Fact and dimension table definitions
  - Grain, keys, and relationships
  - Design rationale and best practices

## Analytics Scenarios
- **Monthly Sales Drill-Down:** Analyze sales from year to quarter to month
- **Top 10 Products by Revenue:** Identify best-sellers and revenue drivers
- **Customer Segmentation:** Group customers by spend for targeted marketing
- See `analytics_queries.sql` for full query details and sample outputs

## Outputs
- Star schema tables in `fleximart_dw` database
- Analytical query results for business reporting and dashboards

## Troubleshooting
- Ensure MySQL server is running and accessible
- Check for schema/data load errors in the MySQL client
- Review `star_schema_design.md` for schema details

## Contact
- For support, schema changes, or advanced analytics, contact the project maintainer or open an issue.
