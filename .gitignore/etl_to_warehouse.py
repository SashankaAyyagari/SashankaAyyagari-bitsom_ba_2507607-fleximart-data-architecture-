"""
ETL Script: Load Operational Data into FlexiMart Data Warehouse Star Schema

Steps:
1. Extract sales, product, and customer data from operational DB (MySQL)
2. Transform to match warehouse schema (surrogate keys, date dimension, etc.)
3. Load into fact_sales and dimension tables (MySQL)
"""


import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime


# Source and target DB connection strings
SOURCE_DB = 'mysql+pymysql://root:password@localhost:3306/fleximart'
WAREHOUSE_DB = 'mysql+pymysql://root:password@localhost:3306/fleximart_dw'

# Ensure warehouse DB exists
root_engine = create_engine('mysql+pymysql://root:password@localhost:3306/')
with root_engine.connect() as conn:
    conn.execute(text('CREATE DATABASE IF NOT EXISTS fleximart_dw'))

# Connect to source and warehouse
source_engine = create_engine(SOURCE_DB)
warehouse_engine = create_engine(WAREHOUSE_DB)

# 1. Extract data from operational DB
customers = pd.read_sql('SELECT * FROM customers', source_engine)
products = pd.read_sql('SELECT * FROM products', source_engine)
sales = pd.read_sql('SELECT * FROM sales', source_engine)

# 2. Transform data for warehouse schema
# --- Date Dimension ---
sales['date'] = pd.to_datetime(sales['date'])
date_dim = sales['date'].drop_duplicates().sort_values().reset_index(drop=True)
date_dim_df = pd.DataFrame({
    'full_date': date_dim,
    'day_of_week': date_dim.dt.day_name(),
    'day_of_month': date_dim.dt.day,
    'month': date_dim.dt.month,
    'month_name': date_dim.dt.month_name(),
    'quarter': 'Q' + date_dim.dt.quarter.astype(str),
    'year': date_dim.dt.year,
    'is_weekend': date_dim.dt.dayofweek >= 5
})
date_dim_df['date_key'] = range(1, len(date_dim_df) + 1)


# --- Product Dimension ---
products['product_key'] = range(1, len(products) + 1)
# Add subcategory if missing, default to 'General'
if 'subcategory' not in products.columns:
    products['subcategory'] = 'General'
product_dim_df = products.rename(columns={
    'product_id': 'product_id',
    'name': 'product_name',
    'category': 'category',
    'subcategory': 'subcategory',
    'price': 'unit_price'
})
product_dim_df = product_dim_df[['product_key', 'product_id', 'product_name', 'category', 'subcategory', 'unit_price']]

# --- Customer Dimension ---
customers['customer_key'] = range(1, len(customers) + 1)
# Create customer_name from first_name + last_name if needed
if 'customer_name' not in customers.columns:
    if 'first_name' in customers.columns and 'last_name' in customers.columns:
        customers['customer_name'] = customers['first_name'].fillna('') + ' ' + customers['last_name'].fillna('')
    else:
        customers['customer_name'] = customers.get('name', 'Unknown')
# Add missing columns with default values
if 'state' not in customers.columns:
    customers['state'] = 'Unknown'
if 'customer_segment' not in customers.columns:
    customers['customer_segment'] = 'Unknown'
customer_dim_df = customers.rename(columns={
    'customer_id': 'customer_id',
    'customer_name': 'customer_name',
    'city': 'city',
    'state': 'state',
    'customer_segment': 'customer_segment'
})
customer_dim_df = customer_dim_df[['customer_key', 'customer_id', 'customer_name', 'city', 'state', 'customer_segment']]

# --- Fact Table ---
# Map surrogate keys
sales = sales.merge(date_dim_df[['date_key', 'full_date']], left_on='date', right_on='full_date', how='left')
sales = sales.merge(product_dim_df[['product_key', 'product_id']], on='product_id', how='left')
sales = sales.merge(customer_dim_df[['customer_key', 'customer_id']], on='customer_id', how='left')
fact_sales_df = sales.rename(columns={
    'quantity': 'quantity_sold',
    'unit_price': 'unit_price'
})
# Ensure unit_price exists and fill missing values
if 'unit_price' not in fact_sales_df.columns:
    fact_sales_df['unit_price'] = sales['unit_price'] if 'unit_price' in sales.columns else 0
fact_sales_df['unit_price'] = pd.to_numeric(fact_sales_df['unit_price'], errors='coerce').fillna(0)
fact_sales_df['discount_amount'] = 0
fact_sales_df['total_amount'] = fact_sales_df['quantity_sold'] * fact_sales_df['unit_price']
fact_sales_df = fact_sales_df[['date_key', 'product_key', 'customer_key', 'quantity_sold', 'unit_price', 'discount_amount', 'total_amount']]

# 3. Load into warehouse tables
# Replace existing data for demo
for table, df in [
    ('dim_date', date_dim_df),
    ('dim_product', product_dim_df),
    ('dim_customer', customer_dim_df),
    ('fact_sales', fact_sales_df)
]:
    df.to_sql(table, warehouse_engine, if_exists='replace', index=False)

print('ETL to warehouse completed.')
