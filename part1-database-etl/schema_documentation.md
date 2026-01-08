# Schema Documentation: FlexiMart Operational Database

## Entity-Relationship Description

### ENTITY: customers
**Purpose:** Stores customer information
**Attributes:**
- customer_id: Unique identifier for each customer (Primary Key)
- first_name: Customer's first name
- last_name: Customer's last name
- email: Customer's email address (unique)
- phone: Customer's phone number
- city: City of residence
- registration_date: Date the customer registered

**Relationships:**
- One customer can place MANY orders (1:M with orders table)

---

### ENTITY: products
**Purpose:** Stores product information
**Attributes:**
- product_id: Unique identifier for each product (Primary Key)
- product_name: Name of the product
- category: Product category (e.g., Electronics, Fashion)
- price: Unit price of the product
- stock_quantity: Number of units available in stock

**Relationships:**
- One product can appear in MANY order_items (1:M with order_items table)

---

### ENTITY: orders
**Purpose:** Stores order transactions
**Attributes:**
- order_id: Unique identifier for each order (Primary Key)
- customer_id: Reference to the customer who placed the order (Foreign Key)
- order_date: Date the order was placed
- total_amount: Total value of the order
- status: Order status (e.g., Pending, Completed)

**Relationships:**
- One order can have MANY order_items (1:M with order_items table)
- Each order is placed by ONE customer (M:1 with customers table)

---

### ENTITY: order_items
**Purpose:** Stores individual items within an order
**Attributes:**
- order_item_id: Unique identifier for each order item (Primary Key)
- order_id: Reference to the order (Foreign Key)
- product_id: Reference to the product (Foreign Key)
- quantity: Number of units ordered
- unit_price: Price per unit at the time of order
- subtotal: Total price for this item (quantity × unit_price)

**Relationships:**
- Each order_item belongs to ONE order (M:1 with orders table)
- Each order_item refers to ONE product (M:1 with products table)

---

## Normalization Explanation

The FlexiMart operational database schema is designed to be in Third Normal Form (3NF) to ensure data integrity and minimize redundancy. In 3NF, every non-key attribute is fully functionally dependent on the primary key, and there are no transitive dependencies.

**Functional Dependencies:**
- In the customers table, all attributes (first_name, last_name, email, phone, city, registration_date) depend solely on customer_id.
- In the products table, all attributes depend on product_id.
- In the orders table, all attributes depend on order_id.
- In the order_items table, all attributes depend on order_item_id.

**Avoiding Anomalies:**
- **Update Anomaly:** Customer information is stored only once in the customers table. Updating a customer's email or phone number does not require changes elsewhere.
- **Insert Anomaly:** New products or customers can be added independently. Orders require valid customer and product references, ensuring referential integrity.
- **Delete Anomaly:** Deleting an order does not remove customer or product data. Deleting a customer or product is restricted if referenced in orders/order_items, preventing orphan records.

This design supports efficient queries, maintains data consistency, and prevents duplication. By separating entities and using foreign keys, the schema ensures that each piece of information is stored in only one place, and relationships are managed through references. This structure is scalable and robust for transactional operations in a retail environment.

---

## Sample Data Representation

### customers
| customer_id | first_name | last_name | email                  | phone         | city      | registration_date |
|-------------|------------|-----------|------------------------|--------------|-----------|-------------------|
| 1           | Rahul      | Sharma    | rahul.sharma@gmail.com | 9876543210   | Bangalore | 2023-01-15        |
| 2           | Priya      | Patel     | priya.patel@yahoo.com  | 9988776655   | Mumbai    | 2023-02-20        |

### products
| product_id | product_name         | category    | price   | stock_quantity |
|------------|---------------------|-------------|---------|---------------|
| 1          | Samsung Galaxy S21  | Electronics | 45999.0 | 150           |
| 2          | Nike Running Shoes  | Fashion     | 3499.0  | 80            |

### orders
| order_id | customer_id | order_date  | total_amount | status   |
|----------|-------------|------------|--------------|----------|
| 1        | 1           | 2024-01-15 | 45999.0      | Completed|
| 2        | 2           | 2024-01-16 | 6998.0       | Completed|

### order_items
| order_item_id | order_id | product_id | quantity | unit_price | subtotal |
|---------------|----------|------------|----------|------------|----------|
| 1             | 1        | 1          | 1        | 45999.0    | 45999.0  |
| 2             | 2        | 2          | 2        | 3499.0     | 6998.0   |
