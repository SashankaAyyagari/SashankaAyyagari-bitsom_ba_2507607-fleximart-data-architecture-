# NoSQL Justification Report

## Section A: Limitations of RDBMS

Relational databases (RDBMS) are built on fixed schemas, which makes them less flexible when handling highly diverse product catalogs. In FlexiMart’s case, products like laptops (with attributes such as RAM and processor) and shoes (with size and color) require different sets of attributes. In an RDBMS, this leads to either a very sparse, wide table with many nullable columns, or a complex web of related tables, both of which are hard to maintain and query efficiently.

Frequent schema changes are also problematic in RDBMS. Adding new product types with unique attributes requires altering the table structure or creating new tables, which can be disruptive, time-consuming, and error-prone, especially as the catalog grows and evolves rapidly.

Additionally, storing customer reviews as nested data (e.g., each product having an array of review objects) is not natively supported in relational databases. Instead, reviews must be stored in separate tables and joined via foreign keys, making queries for product details and their reviews more complex and less performant. These limitations make RDBMS less ideal for highly dynamic, hierarchical, or semi-structured data scenarios like FlexiMart’s expanding catalog.

## Section B: NoSQL Benefits

MongoDB, a leading NoSQL document database, addresses the limitations of traditional RDBMS by offering a flexible, schema-less design. Its document-oriented structure allows each product to have its own set of attributes, so laptops can store RAM and processor details, while shoes can store size and color, all within the same collection. This eliminates the need for wide, sparse tables or constant schema alterations, making it easy to add new product types or attributes without downtime or complex migrations.

MongoDB also supports embedded documents, enabling customer reviews to be stored directly within the product document as nested arrays. This makes it simple and efficient to retrieve a product along with all its reviews in a single query, improving performance and reducing the need for complex joins.

Additionally, MongoDB is designed for horizontal scalability. It can distribute data across multiple servers (sharding), allowing FlexiMart to handle large volumes of diverse product data and high traffic loads as the business grows. This combination of flexibility, embedded data, and scalability makes MongoDB well-suited for dynamic, evolving product catalogs and rich, hierarchical data structures.

## Section C: Trade-offs

While MongoDB offers flexibility and scalability, it also comes with trade-offs compared to MySQL. First, MongoDB does not support multi-document ACID transactions as robustly as MySQL, which can make complex, cross-collection updates less reliable and harder to manage. This can be a concern for applications requiring strong consistency and transactional integrity. Second, MongoDB’s flexible schema can lead to inconsistent data if not carefully managed, as there are no enforced constraints like foreign keys or strict data types. This increases the risk of data anomalies and may require additional validation at the application level to maintain data quality.
