import os
from pathlib import Path
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, DateTime
from dateutil import parser


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "cleaned"
os.makedirs(CLEAN_DIR, exist_ok=True)


def normalize_phone(p):
    if pd.isna(p):
        return None
    s = str(p).strip()
    digits = ''.join(ch for ch in s if ch.isdigit())
    # Standardize Indian numbers to +91-XXXXXXXXXX
    if len(digits) == 10:
        # If number starts with 9, 8, or 7, assume Indian mobile
        if digits[0] in ['9', '8', '7']:
            return f"+91-{digits}"
        # If number starts with 0, remove and check again
        if digits[0] == '0' and len(digits) == 10:
            digits = digits[1:]
            if digits[0] in ['9', '8', '7']:
                return f"+91-{digits}"
        return f"+1-{digits}"
    if len(digits) == 11 and digits[0] == '0':
        # Remove leading 0 and check for Indian mobile
        digits = digits[1:]
        if digits[0] in ['9', '8', '7']:
            return f"+91-{digits}"
        return f"+1-{digits}"
    if len(digits) == 12 and digits.startswith('91'):
        return f"+91-{digits[2:]}"
    if len(digits) > 10:
        return f"+{digits}"
    return digits


def clean_customers(inp: Path, out: Path):
    df = pd.read_csv(inp)
    # If only one column, split quoted header and rows
    if len(df.columns) == 1 and ',' in df.columns[0]:
        # Read raw lines
        with open(inp, 'r', encoding='utf-8') as f:
            lines = [line.strip().replace('"', '') for line in f.readlines()]
        header = lines[0].split(',')
        data = [line.split(',') for line in lines[1:]]
        df = pd.DataFrame(data, columns=[h.strip() for h in header])
    else:
        df.columns = [c.strip() for c in df.columns]
    # Fill missing/empty emails with unique placeholder
    if 'email' in df.columns:
        def fix_email(val, idx):
            if pd.isna(val) or str(val).strip() == '':
                return f'missing_{idx}@example.com'
            return str(val).strip()
        df['email'] = [fix_email(val, idx) for idx, val in enumerate(df['email'])]
    else:
        df['email'] = [f'missing_{idx}@example.com' for idx in range(len(df))]
    if 'phone' in df.columns:
        df['phone'] = df['phone'].apply(normalize_phone)
    if 'customer_id' in df.columns:
        df = df.sort_values('customer_id').drop_duplicates('customer_id', keep='first')
    else:
        if 'name' in df.columns and 'phone' in df.columns:
            df = df.drop_duplicates(subset=['name', 'phone'], keep='first')
        else:
            df = df.drop_duplicates(keep='first')
    # Ensure columns match schema.sql
    # If customer_id is not integer, create surrogate integer id
    # Map customer_id like 'C001' to integer 1, etc.
    if 'customer_id' in df.columns:
        def cust_id_to_int(val):
            if pd.isna(val):
                return None
            if isinstance(val, str) and val.startswith('C'):
                try:
                    return int(val[1:])
                except Exception:
                    return None
            try:
                return int(val)
            except Exception:
                return None
        df['customer_id'] = df['customer_id'].apply(cust_id_to_int)
    else:
        df['customer_id'] = range(1, len(df) + 1)
    # Only keep columns in schema.sql
    # Ensure registration_date is in YYYY-MM-DD format
    if 'registration_date' in df.columns:
        def fix_date(val):
            if pd.isna(val):
                return None
            try:
                d = parser.parse(str(val), dayfirst=True)
                return d.strftime('%Y-%m-%d')
            except Exception:
                return None
        df['registration_date'] = df['registration_date'].apply(fix_date)
    cols = ['customer_id', 'first_name', 'last_name', 'email', 'phone', 'city', 'registration_date']
    for col in cols:
        if col not in df.columns:
            df[col] = None
    df = df[cols]
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return df


def normalize_category(cat: str):
    if pd.isna(cat):
        return 'Unknown'
    s = cat.strip().lower()
    mapping = {
        'electronics': 'Electronics',
        'electronix': 'Electronics',
        'home': 'Home',
        'home goods': 'Home',
        'apparel': 'Apparel',
        'clothing': 'Apparel',
    }
    return mapping.get(s, s.title())


def clean_products(inp: Path, out: Path):
    # Robust CSV parsing for quoted/dirty files
    try:
        df = pd.read_csv(inp)
        if len(df.columns) == 1:
            # Try manual parsing for quoted header/rows
            with open(inp, 'r', encoding='utf-8') as f:
                lines = [line.strip().replace('"', '') for line in f.readlines()]
            header = lines[0].split(',')
            data = [line.split(',') for line in lines[1:]]
            df = pd.DataFrame(data, columns=[h.strip() for h in header])
    except Exception:
        with open(inp, 'r', encoding='utf-8') as f:
            lines = [line.strip().replace('"', '') for line in f.readlines()]
        header = lines[0].split(',')
        data = [line.split(',') for line in lines[1:]]
        df = pd.DataFrame(data, columns=[h.strip() for h in header])
    df.columns = [c.strip() for c in df.columns]
    # Map product_id like 'P001' to integer 1, etc.
    if 'product_id' in df.columns:
        def prod_id_to_int(val):
            if pd.isna(val):
                return None
            if isinstance(val, str) and val.startswith('P'):
                try:
                    return int(val[1:])
                except Exception:
                    return None
            try:
                return int(val)
            except Exception:
                return None
        df['product_id'] = df['product_id'].apply(prod_id_to_int)
    else:
        df['product_id'] = range(1, len(df) + 1)
    # Clean product_name
    if 'product_name' in df.columns:
        df['product_name'] = df['product_name'].fillna('').apply(lambda x: str(x).strip())
    else:
        df['product_name'] = [f'UnknownProduct_{idx}' for idx in range(len(df))]
    # Clean category
    if 'category' in df.columns:
        df['category'] = df['category'].apply(normalize_category)
    else:
        df['category'] = 'Unknown'
    # Clean price
    if 'price' in df.columns:
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        median_price = df['price'].median(skipna=True)
        df['price'] = df['price'].fillna(median_price)
    else:
        df['price'] = 0.0
    # Clean stock_quantity
    if 'stock_quantity' in df.columns:
        df['stock_quantity'] = pd.to_numeric(df['stock_quantity'], errors='coerce').fillna(0).astype(int)
    elif 'stock' in df.columns:
        df['stock_quantity'] = pd.to_numeric(df['stock'], errors='coerce').fillna(0).astype(int)
    else:
        df['stock_quantity'] = 0
    # Final column order
    cols = ['product_id', 'product_name', 'category', 'price', 'stock_quantity']
    for col in cols:
        if col not in df.columns:
            df[col] = None
    df = df[cols]
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return df


def parse_date(val):
    if pd.isna(val):
        return None
    try:
        return parser.parse(str(val))
    except Exception:
        return None


def clean_sales(inp: Path, out: Path):
    # Robust CSV parsing for sales
    try:
        df = pd.read_csv(inp)
        if len(df.columns) == 1:
            # Try manual parsing for quoted header/rows
            with open(inp, 'r', encoding='utf-8') as f:
                lines = [line.strip().replace('"', '') for line in f.readlines()]
            header = lines[0].split(',')
            data = [line.split(',') for line in lines[1:]]
            df = pd.DataFrame(data, columns=[h.strip() for h in header])
    except Exception:
        with open(inp, 'r', encoding='utf-8') as f:
            lines = [line.strip().replace('"', '') for line in f.readlines()]
        header = lines[0].split(',')
        data = [line.split(',') for line in lines[1:]]
        df = pd.DataFrame(data, columns=[h.strip() for h in header])
    df.columns = [c.strip() for c in df.columns]
    # Add total_amount column for ETL aggregation
    if 'quantity' in df.columns and 'unit_price' in df.columns:
        df['total_amount'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(1).astype(float) * pd.to_numeric(df['unit_price'], errors='coerce').fillna(0).astype(float)
    # Fix date column
    if 'transaction_date' in df.columns:
        df['date'] = df['transaction_date'].apply(parse_date)
        df = df[~df['date'].isna()].copy()
    else:
        df['date'] = '1970-01-01'
    # Map customer_id and product_id to integer keys
    if 'customer_id' in df.columns:
        def cust_id_to_int(val):
            if pd.isna(val):
                return None
            if isinstance(val, str) and val.startswith('C'):
                try:
                    return int(val[1:])
                except Exception:
                    return None
            try:
                return int(val)
            except Exception:
                return None
        df['customer_id'] = df['customer_id'].apply(cust_id_to_int)
    if 'product_id' in df.columns:
        def prod_id_to_int(val):
            if pd.isna(val):
                return None
            if isinstance(val, str) and val.startswith('P'):
                try:
                    return int(val[1:])
                except Exception:
                    return None
            try:
                return int(val)
            except Exception:
                return None
        df['product_id'] = df['product_id'].apply(prod_id_to_int)
    if 'transaction_id' in df.columns:
        df = df.drop_duplicates('transaction_id', keep='first')
    if 'quantity' in df.columns:
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(1).astype(int)
    else:
        df['quantity'] = 1
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return df


def get_engine():
    url = os.getenv('DATABASE_URL')
    if not url:
        raise RuntimeError("Set DATABASE_URL env var (e.g. mysql+pymysql://user:pw@host/db)")
    # Enforce MySQL-only usage
    if not url.startswith('mysql') and not url.startswith('mysql+pymysql'):
        raise RuntimeError('This ETL only supports MySQL. Provide a mysql+pymysql:// URL in DATABASE_URL')
    return create_engine(url)


def create_tables_and_load(customers_df, products_df, sales_df):
    engine = get_engine()
    meta = MetaData()

    customers = Table(
        'customers', meta,
        Column('customer_id', Integer, primary_key=True, autoincrement=False),
        Column('name', String(255)),
        Column('email', String(255)),
        Column('phone', String(50)),
        Column('city', String(100)),
        Column('registration_date', String(20)),
    )

    products = Table(
        'products', meta,
        Column('product_id', Integer, primary_key=True, autoincrement=False),
        Column('name', String(255)),
        Column('category', String(100)),
        Column('price', Float),
        Column('stock', Integer),
    )

    sales = Table(
        'sales', meta,
        Column('sale_id', Integer, primary_key=True, autoincrement=True),
        Column('transaction_id', String(100)),
        Column('date', DateTime),
        Column('customer_id', Integer),
        Column('product_id', Integer),
        Column('quantity', Integer),
        Column('total_amount', Float),
    )

    # Drop customers table if exists to avoid schema mismatch
    from sqlalchemy import text
    with engine.connect() as conn:
        conn.execute(text("DROP TABLE IF EXISTS customers;"))
        conn.execute(text("DROP TABLE IF EXISTS products;"))
        conn.execute(text("DROP TABLE IF EXISTS sales;"))
    meta.create_all(engine)

    with engine.begin() as conn:
        customers_df.to_sql('customers', conn, if_exists='append', index=False)

        if 'product_id' in products_df.columns:
            products_df.to_sql('products', conn, if_exists='append', index=False)
        else:
            products_df = products_df.reset_index().rename(columns={'index': 'product_id'})
            products_df['product_id'] = products_df['product_id'] + 1
            products_df.to_sql('products', conn, if_exists='append', index=False)

        # Ensure sales table is loaded with cleaned sales data
        sales_to_load = sales_df.copy()
        # Only keep columns that exist in the sales table schema
        expected_cols = ['transaction_id', 'date', 'customer_id', 'product_id', 'quantity', 'total_amount']
        for col in expected_cols:
            if col not in sales_to_load.columns:
                sales_to_load[col] = None
        sales_to_load = sales_to_load[expected_cols]
        # Convert date column to datetime
        if 'date' in sales_to_load.columns:
            sales_to_load['date'] = pd.to_datetime(sales_to_load['date'], errors='coerce')
        sales_to_load.to_sql('sales', conn, if_exists='append', index=False)


def main():
    customers_in = RAW_DIR / 'customers_raw.csv'
    products_in = RAW_DIR / 'products_raw.csv'
    sales_in = RAW_DIR / 'sales_raw.csv'

    customers_out = CLEAN_DIR / 'customers_clean.csv'
    products_out = CLEAN_DIR / 'products_clean.csv'
    sales_out = CLEAN_DIR / 'sales_clean.csv'

    # Data quality metrics
    dq = {}

    # Customers
    print('Cleaning customers...')
    raw_customers = pd.read_csv(customers_in)
    n_customers_raw = len(raw_customers)
    n_customers_dup = n_customers_raw - raw_customers.drop_duplicates('customer_id' if 'customer_id' in raw_customers.columns else None).shape[0]
    n_customers_missing = raw_customers.isna().sum().sum()
    customers_df = clean_customers(customers_in, customers_out)
    n_customers_loaded = len(customers_df)
    dq['customers'] = {
        'processed': n_customers_raw,
        'duplicates_removed': n_customers_dup,
        'missing_handled': n_customers_missing,
        'loaded': n_customers_loaded
    }

    # Products
    print('Cleaning products...')
    raw_products = pd.read_csv(products_in)
    n_products_raw = len(raw_products)
    n_products_dup = n_products_raw - raw_products.drop_duplicates('product_id' if 'product_id' in raw_products.columns else None).shape[0]
    n_products_missing = raw_products.isna().sum().sum()
    products_df = clean_products(products_in, products_out)
    n_products_loaded = len(products_df)
    dq['products'] = {
        'processed': n_products_raw,
        'duplicates_removed': n_products_dup,
        'missing_handled': n_products_missing,
        'loaded': n_products_loaded
    }

    # Sales
    print('Cleaning sales...')
    raw_sales = pd.read_csv(sales_in)
    n_sales_raw = len(raw_sales)
    n_sales_dup = n_sales_raw - raw_sales.drop_duplicates('transaction_id' if 'transaction_id' in raw_sales.columns else None).shape[0]
    n_sales_missing = raw_sales.isna().sum().sum()
    sales_df = clean_sales(sales_in, sales_out)
    n_sales_loaded = len(sales_df)
    dq['sales'] = {
        'processed': n_sales_raw,
        'duplicates_removed': n_sales_dup,
        'missing_handled': n_sales_missing,
        'loaded': n_sales_loaded
    }

    print('Creating schema from SQL file...')
    execute_schema_sql()
    print('Loading into database...')
    create_tables_and_load_v2(customers_df, products_df, sales_df)
    print('Verifying table schemas...')
    verify_table_schemas()
    print('Previewing table data...')
    preview_table_data()
    print('ETL completed.')

    # Write data quality report
    report_lines = [
        'DATA QUALITY REPORT',
        '===================',
        '',
        'File: customers_raw.csv',
        f"  Records processed: {dq['customers']['processed']}",
        f"  Duplicates removed: {dq['customers']['duplicates_removed']}",
        f"  Missing values handled: {dq['customers']['missing_handled']}",
        f"  Records loaded: {dq['customers']['loaded']}",
        '',
        'File: products_raw.csv',
        f"  Records processed: {dq['products']['processed']}",
        f"  Duplicates removed: {dq['products']['duplicates_removed']}",
        f"  Missing values handled: {dq['products']['missing_handled']}",
        f"  Records loaded: {dq['products']['loaded']}",
        '',
        'File: sales_raw.csv',
        f"  Records processed: {dq['sales']['processed']}",
        f"  Duplicates removed: {dq['sales']['duplicates_removed']}",
        f"  Missing values handled: {dq['sales']['missing_handled']}",
        f"  Records loaded: {dq['sales']['loaded']}",
        ''
    ]
    report_path = Path(__file__).parent / 'data_quality_report.txt'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

def execute_schema_sql():
    engine = get_engine()
    schema_path = Path(__file__).parent / 'schema.sql'
    with open(schema_path, 'r', encoding='utf-8') as f:
        sql = f.read()
    from sqlalchemy import text
    with engine.connect() as conn:
        for statement in sql.split(';'):
            stmt = statement.strip()
            if stmt:
                conn.execute(text(stmt))

def create_tables_and_load_v2(customers_df, products_df, sales_df):
    """
    Rewritten with consistent 4-space indentation. Drops and recreates all tables, loads customers, products, sales, orders, and order_items.
    Ensures the sales table is always loaded from the cleaned DataFrame.
    """
    engine = get_engine()
    from sqlalchemy import text
    # Drop all tables to avoid schema mismatch
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS=0;"))
        conn.execute(text("DROP TABLE IF EXISTS order_items;"))
        conn.execute(text("DROP TABLE IF EXISTS orders;"))
        conn.execute(text("DROP TABLE IF EXISTS sales;"))
        conn.execute(text("DROP TABLE IF EXISTS products;"))
        conn.execute(text("DROP TABLE IF EXISTS customers;"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS=1;"))
    # Recreate tables from schema.sql
    execute_schema_sql()
    # Load customers
    customers_df.to_sql('customers', engine, if_exists='append', index=False)
    # Load products
    products_df.to_sql('products', engine, if_exists='append', index=False)
    # --- Ensure sales table is loaded ---
    sales_to_load = sales_df.copy()
    expected_cols = ['transaction_id', 'date', 'customer_id', 'product_id', 'quantity', 'total_amount']
    for col in expected_cols:
        if col not in sales_to_load.columns:
            sales_to_load[col] = None
    sales_to_load = sales_to_load[expected_cols]
    if 'date' in sales_to_load.columns:
        sales_to_load['date'] = pd.to_datetime(sales_to_load['date'], errors='coerce')
    sales_to_load.to_sql('sales', engine, if_exists='append', index=False)
    # --- Orders and order_items logic ---
    def txn_id_to_int(val):
        if pd.isna(val):
            return None
        if isinstance(val, str) and val.startswith('T'):
            try:
                return int(val[1:])
            except Exception:
                return None
        try:
            return int(val)
        except Exception:
            return None
    sales_df['order_id'] = sales_df['transaction_id'].apply(txn_id_to_int)
    # Orders
    orders = sales_df.groupby(['order_id', 'customer_id', 'date']).agg({
        'total_amount': 'sum'
    }).reset_index()
    orders['status'] = 'Completed'
    orders.rename(columns={'date': 'order_date'}, inplace=True)
    orders = orders[['order_id', 'customer_id', 'order_date', 'total_amount', 'status']]
    orders.to_sql('orders', engine, if_exists='append', index=False)
    # Order items
    order_items = sales_df.copy()
    order_items['unit_price'] = order_items['total_amount'] / order_items['quantity']
    order_items['subtotal'] = order_items['total_amount']
    order_items['order_id'] = order_items['transaction_id'].apply(txn_id_to_int)
    order_items = order_items[['order_id', 'product_id', 'quantity', 'unit_price', 'subtotal']]
    valid_order_ids = set(orders['order_id'].dropna().astype(int))
    valid_product_ids = set(products_df['product_id'].dropna().astype(int))
    order_items = order_items.dropna(subset=['order_id', 'product_id'])
    order_items = order_items[
        order_items['order_id'].astype(int).isin(valid_order_ids) &
        order_items['product_id'].astype(int).isin(valid_product_ids)
    ]
    order_items.to_sql('order_items', engine, if_exists='append', index=False)

def preview_table_data():
    from sqlalchemy import text
    engine = get_engine()
    tables = ['customers', 'products', 'sales', 'orders', 'order_items']
    with engine.connect() as conn:
        for table in tables:
            print(f'\nFirst 5 rows of table: {table}')
            result = conn.execute(text(f"SELECT * FROM {table} LIMIT 5"))
            for row in result:
                print(row)

def verify_table_schemas():
    from sqlalchemy import text
    engine = get_engine()
    tables = ['customers', 'products', 'sales', 'orders', 'order_items']
    with engine.connect() as conn:
        for table in tables:
            print(f'\nSchema for table: {table}')
            result = conn.execute(text(f"DESCRIBE {table}"))
            for row in result:
                print(row)


if __name__ == '__main__':
    main()
