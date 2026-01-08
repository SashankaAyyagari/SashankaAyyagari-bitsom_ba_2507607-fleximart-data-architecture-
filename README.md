
# FlexiMart Data Architecture Project
**Student Name:** Sashanka Ayyagari  
**Student ID:** bitsom_ba_2507607  
**Email:** sai.avnss@gmail.com  
**Date:** 08.01.2026

## Project Overview

This project implements a complete data architecture pipeline for a retail business, covering ETL, NoSQL, and data warehousing. It demonstrates robust data cleaning, schema design, and analytics using Python, MySQL, and MongoDB. The solution enables operational reporting, flexible product catalog management, and advanced business intelligence.

## Repository Structure
```
├── part1-database-etl/
│   ├── etl_pipeline.py
│   ├── schema_documentation.md
│   ├── business_queries.sql
│   └── data_quality_report.txt
├── part2-nosql/
│   ├── nosql_analysis.md
│   ├── mongodb_operations.js
│   └── products_catalog.json
├── part3-datawarehouse/
│   ├── star_schema_design.md
│   ├── warehouse_schema.sql
│   ├── warehouse_data.sql
│   └── analytics_queries.sql
└── README.md
```

## Technologies Used

- Python 3.x, pandas, mysql-connector-python
- MySQL 8.0 / PostgreSQL 14
- MongoDB 6.0

## Setup Instructions

### Database Setup

```bash
# Create databases
mysql -u root -p -e "CREATE DATABASE fleximart;"
mysql -u root -p -e "CREATE DATABASE fleximart_dw;"

# Run Part 1 - ETL Pipeline
python part1-database-etl/etl_pipeline.py

# Run Part 1 - Business Queries
mysql -u root -p fleximart < part1-database-etl/business_queries.sql

# Run Part 3 - Data Warehouse
mysql -u root -p fleximart_dw < part3-datawarehouse/warehouse_schema.sql
mysql -u root -p fleximart_dw < part3-datawarehouse/warehouse_data.sql
mysql -u root -p fleximart_dw < part3-datawarehouse/analytics_queries.sql
```

### MongoDB Setup

```bash
mongosh < part2-nosql/mongodb_operations.js
```

## Overview
This project demonstrates a complete data architecture pipeline for a retail business, including:
- Relational ETL and operational database (MySQL)
- NoSQL product catalog and review analytics (MongoDB)
- Data warehouse star schema for business intelligence (MySQL)

The project is organized into three main parts:
- **Part 1:** Relational ETL and MySQL operational database
- **Part 2:** NoSQL (MongoDB) product catalog and review analytics
- **Part 3:** Data warehouse (star schema) and analytics

---

## Part 1: Relational ETL and MySQL Operational Database

### Purpose
- Clean and transform raw CSVs (customers, products, sales)
- Load cleaned data into a MySQL database (`fleximart`)
- Provide a robust, normalized operational data store

### Folder: `part1-database-etl/`

### Key Files
- `etl_pipeline.py`: Main ETL script
- `schema.sql`: MySQL schema for operational DB
- `requirements.txt`: Python dependencies
- `data/raw/`: Place raw CSVs here (`customers_raw.csv`, `products_raw.csv`, `sales_raw.csv`)
- `data/cleaned/`: Cleaned output CSVs

### Prerequisites
- Python 3.8+
- MySQL server (for production)
- Install Python dependencies:
  ```bash
  pip install -r part1-database-etl/requirements.txt
  ```

### Configuration
- Set the `DATABASE_URL` environment variable for MySQL:
  ```bash
  # PowerShell
  $env:DATABASE_URL = 'mysql+pymysql://root:password@localhost/fleximart'
  # Unix
  export DATABASE_URL='mysql+pymysql://root:password@localhost/fleximart'
  ```
- If MySQL is unreachable, the script falls back to SQLite (`etl_fallback.db`).

### Running the ETL
- Run the ETL pipeline:
  ```bash
  python part1-database-etl/etl_pipeline.py
  # or
  py part1-database-etl/etl_pipeline.py
  ```

### What the ETL Does
- **Extract:** Reads raw CSVs, handles quoted/dirty files
- **Transform:**
  - Removes duplicates
  - Handles missing values (e.g., default emails, fill numeric)
  - Standardizes phone numbers
  - Normalizes categories
  - Parses and formats dates
  - Maps legacy IDs, creates surrogate keys
- **Load:**
  - Creates tables and loads data into MySQL (`fleximart`)
  - If MySQL is not available, loads into SQLite fallback

### Outputs
- Cleaned CSVs in `data/cleaned/`
- MySQL tables: `customers`, `products`, `sales`


---

## Part 2: NoSQL (MongoDB) Product Catalog & Review Analytics

### Purpose
- Demonstrate flexible, schema-less data modeling for product catalogs and reviews
- Enable advanced queries and aggregations not possible in strict RDBMS

### Folder: `part2-nosql/`

### Key Files
- `products_catalog.json`: Sample product catalog with embedded reviews/specs
- `mongodb_operations.js`: Example MongoDB queries and aggregations

### Prerequisites
- MongoDB server (local or Atlas)
- Node.js (for running JS scripts)

### Loading Data
- Import the product catalog:
  ```bash
  mongoimport --db fleximart_nosql --collection products --file part2-nosql/products_catalog.json --jsonArray
  ```

### Example MongoDB Operations
- Load, query, and aggregate product and review data
- Example queries in `mongodb_operations.js`:
  - Find top-rated products
  - Aggregate average ratings by category
  - Search products by specification
  - Analyze review sentiment

---

## Part 3: Data Warehouse (Star Schema) & Analytics

### Purpose
- Enable business intelligence and analytics using a star schema
- Support drill-down, product performance, and customer segmentation analysis

### Folder: `part3-datawarehouse/`

### Key Files
- `warehouse_schema.sql`: DDL for star schema (dim_date, dim_product, dim_customer, fact_sales)
- `warehouse_data.sql`: Sample data for all warehouse tables
- `analytics_queries.sql`: Analytical SQL queries for business scenarios
- `star_schema_design.txt`: Documentation of schema design and rationale

### Prerequisites
- MySQL server (for data warehouse)

### Loading the Data Warehouse
- Create the data warehouse database:
  ```bash
  mysql -u root -p -e "CREATE DATABASE fleximart_dw;"
  ```
- Load schema, data, and queries:
  ```bash
  mysql -u root -p fleximart_dw < warehouse_schema.sql
  mysql -u root -p fleximart_dw < warehouse_data.sql
  mysql -u root -p fleximart_dw < analytics_queries.sql
  ```

### Analytics Scenarios
- **Monthly Sales Drill-Down:** Year → Quarter → Month sales
- **Top 10 Products by Revenue:** Revenue, units sold, revenue %
- **Customer Segmentation:** High/Medium/Low value customers by spend
- See `analytics_queries.sql` for full query details

### Outputs
- Star schema tables in `fleximart_dw`
- Analytical query results for business reporting

---

## Project Structure
- `part1-database-etl/`: ETL and operational DB scripts
- `part2-nosql/`: NoSQL product catalog and MongoDB ops
- `part3-datawarehouse/`: Star schema, sample data, analytics
- `warehouse_schema.sql`, `warehouse_data.sql`, `analytics_queries.sql`: Also available in the project root for convenience

---
## Key Learnings

- Gained hands-on experience in designing and implementing ETL pipelines for real-world data.
- Learned to model data for both relational (OLTP) and analytical (OLAP) workloads, including star schema design.
- Explored the strengths of NoSQL for flexible, nested data and advanced aggregations.
- Developed skills in SQL, Python data wrangling, and cross-technology integration.

## Challenges Faced

1. Handling inconsistent and dirty raw data required robust cleaning and normalization logic. This was solved by iterative data profiling and custom transformation functions in Python.
2. Mapping between operational and warehouse schemas (e.g., surrogate keys, denormalization) was complex. Careful schema documentation and automated ETL mapping logic ensured data integrity and consistency.


