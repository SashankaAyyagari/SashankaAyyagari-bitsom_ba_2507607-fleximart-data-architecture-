# Star Schema Design Documentation

## Section 1: Schema Overview

The FlexiMart data warehouse star schema is designed to support efficient analysis of historical sales patterns. The schema consists of a central fact table, `sales_fact`, which records individual sales transactions, and several surrounding dimension tables that provide descriptive context for each fact.

- **Fact Table:**
  - `sales_fact`: Contains measures such as sales amount, quantity sold, and references to dimension tables.

- **Dimension Tables:**
  - `date_dim`: Stores detailed information about each date (day, month, quarter, year).
  - `customer_dim`: Contains customer attributes such as name, location, and registration date.
  - `product_dim`: Describes products, including name, category, and specifications.
  - `store_dim`: (If applicable) Details about store locations or channels.

Each sales record in the fact table is linked to the relevant dimension tables via foreign keys. This structure enables fast, flexible analytical queries, such as sales trends by month, product performance, and customer segmentation, while minimizing data redundancy and supporting historical analysis.

## Section 2: Design Decisions

1. **Granularity Choice:**
The star schema is designed at the transaction line-item level, meaning each row in the fact table represents a single product sold in a specific transaction. This fine granularity allows for the most detailed analysis, enabling queries on individual sales, products, customers, and dates. It supports both high-level summaries and detailed drill-downs, such as analyzing sales by product, customer, or time period.

2. **Surrogate Keys:**
Surrogate keys are used in all dimension tables instead of natural keys (like product codes or customer IDs) to ensure consistency, simplicity, and performance. Surrogate keys are system-generated, unique, and immutable, which avoids issues with changing business keys, duplicate values, or composite keys. They also improve join performance and simplify ETL processes, especially when integrating data from multiple sources.

3. **Drill-Down and Roll-Up Support:**
This design enables powerful drill-down and roll-up operations. Users can start with summary data (e.g., total sales by month) and drill down to more detail (e.g., sales by product or customer). The dimension tables provide hierarchical attributes (e.g., day, month, year in date_dim; category in product_dim) that support flexible aggregation and slicing, making the schema ideal for business intelligence and reporting.
