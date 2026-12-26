import os
import sqlite3
import random
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine

# Fixed so that every run builds exactly the same dataset
SEED = 42
START_DATE = datetime(2025, 7, 1)

class RetailETLPipeline:
    def __init__(self, db_path="db/retail_warehouse.db", schema_path="db/schema.sql"):
        self.db_path = db_path
        self.schema_path = schema_path
        # Connect to SQLite via SQLAlchemy engine
        self.engine = create_engine(f"sqlite:///{db_path}")
        
    def initialize_warehouse(self):
        """Reads the schema.sql file and builds the database tables."""
        print("[INFO] Step 1: Connecting to SQLite and building tables...")
        
        # Double check that the db/ folder exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Read and run the SQL commands from schema.sql
        with sqlite3.connect(self.db_path) as conn:
            with open(self.schema_path, "r") as f:
                conn.executescript(f.read())
        print("[INFO] Success: Tables and indexes built successfully.")

    def generate_mock_data(self):
        """Generates realistic retail data mirroring the UCI Online Retail dataset."""
        print("[INFO] Step 2: Synthesizing realistic retail records...")
        random.seed(SEED)
        
        countries = ['United Kingdom', 'France', 'Germany', 'EIRE', 'Spain']
        categories = {
            'Home Decor': ['Candle', 'Vase', 'Frame', 'Cushion'],
            'Kitchenware': ['Mug', 'Plate', 'Teapot', 'Cutlery'],
            'Office Supplies': ['Notebook', 'Pen Set', 'Organizer'],
            'Apparel': ['Scarf', 'Socks', 'Tote Bag'],
        }
        
        # 1. Generate 500 Unique Customers
        customer_pool = [f"C{10000 + i}" for i in range(500)]
        customers_df = pd.DataFrame({
            'customer_id': customer_pool,
            'country': [random.choice(countries) for _ in customer_pool]
        })
        
        # 2. Generate 150 Unique Products
        product_pool = []
        for i in range(150):
            pid = f"PROD{20000 + i}"
            cat = random.choice(list(categories.keys()))
            desc = f"Vintage {random.choice(categories[cat])} Model {random.randint(10,99)}"
            price = round(random.uniform(2.50, 55.00), 2)
            product_pool.append({
                'product_id': pid, 
                'description': desc, 
                'category': cat, 
                'unit_price': price
            })
        products_df = pd.DataFrame(product_pool)
        
        # 3. Generate 5,000 Invoices (Transactions) spanning one year
        tx_data = []
        start_date = START_DATE
        
        for i in range(5000): 
            invoice_id = f"{100000 + i}"
            
            # Simulate a 5% chance that this invoice is a cancellation/return
            is_cancelled = random.random() < 0.05
            if is_cancelled:
                invoice_id = f"C{invoice_id}"
                
            # Simulate 10% guest checkouts (customer_id is None/Null)
            cust_id = random.choice(customer_pool) if random.random() > 0.1 else None
            
            # Randomize the transaction date/time
            tx_date = start_date + timedelta(days=random.randint(0, 360), hours=random.randint(8, 18))
            
            # Each invoice can have between 1 to 6 different items inside it
            items_count = random.randint(1, 6)
            selected_prods = random.sample(product_pool, items_count)
            
            for prod in selected_prods:
                # Returns get negative quantities, normal sales get positive quantities
                qty = -random.randint(1, 3) if is_cancelled else random.randint(1, 24)
                tx_data.append({
                    'invoice_id': invoice_id,
                    'product_id': prod['product_id'],
                    'customer_id': cust_id,
                    'quantity': qty,
                    'transaction_date': tx_date.strftime('%Y-%m-%d %H:%M:%S')
                })
                
        tx_df = pd.DataFrame(tx_data)
        return tx_df, products_df, customers_df

    def load_data(self, tx_df, products_df, customers_df):
        """Pushes the DataFrames into the SQLite database."""
        print("[INFO] Step 3: Streaming clean data into SQLite tables...")
        
        # to_sql handles the conversion from Pandas DataFrame straight to SQL database rows
        customers_df.to_sql("customers", self.engine, if_exists="append", index=False)
        products_df.to_sql("products", self.engine, if_exists="append", index=False)
        tx_df.to_sql("transactions", self.engine, if_exists="append", index=False)
        
        print(f"\n[SUCCESS] Pipeline Complete!")
        print(f"-> Ingested {len(customers_df)} Customers into the database.")
        print(f"-> Ingested {len(products_df)} Products into the database.")
        print(f"-> Ingested {len(tx_df)} Transaction lines into the database.")

if __name__ == "__main__":
    pipeline = RetailETLPipeline()
    pipeline.initialize_warehouse()
    t_df, p_df, c_df = pipeline.generate_mock_data()
    pipeline.load_data(t_df, p_df, c_df)
