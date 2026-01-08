# Part 2: NoSQL (MongoDB) Product Catalog & Review Analytics

## Overview
This part demonstrates the use of MongoDB for flexible, schema-less data modeling of a product catalog and customer reviews. It highlights the advantages of NoSQL for handling nested, variable, and rapidly evolving data structures, and supports advanced queries and aggregations not possible in strict RDBMS environments.

## Key Files
- `products_catalog.json`: Sample product catalog with embedded specifications and customer reviews for each product.
- `mongodb_operations.js`: Example MongoDB queries and aggregation pipelines for analytics and reporting.
- `nosql_analysis.md`: Analysis of RDBMS limitations, NoSQL benefits, and trade-offs for the FlexiMart use case.

## Prerequisites
- MongoDB server (local installation or MongoDB Atlas cloud instance)
- Node.js (for running JavaScript scripts)

## Loading Data
- Import the product catalog into MongoDB:
  ```bash
  mongoimport --db fleximart_nosql --collection products --file products_catalog.json --jsonArray
  ```
- This will create a `products` collection in the `fleximart_nosql` database, with each document representing a product and its reviews/specs.

## Example MongoDB Operations
- See `mongodb_operations.js` for sample queries and analytics, including:
  - Finding top-rated products
  - Aggregating average ratings by category
  - Searching products by specification (e.g., RAM, brand)
  - Analyzing review sentiment and customer feedback
  - Filtering products by price, stock, or custom attributes

## NoSQL Analysis
- See `nosql_analysis.md` for a discussion of:
  - Why NoSQL is suitable for product catalogs and reviews
  - Limitations of traditional RDBMS for flexible, nested data
  - Trade-offs and best practices for NoSQL adoption

## Outputs
- MongoDB collections for flexible product/review analytics
- Aggregation results for business intelligence and reporting

## Troubleshooting
- Ensure MongoDB is running and accessible
- Use `mongo` shell or MongoDB Compass to inspect collections
- For large imports, check for JSON formatting issues

## Contact
- For support, schema changes, or advanced analytics, contact the project maintainer or open an issue.
