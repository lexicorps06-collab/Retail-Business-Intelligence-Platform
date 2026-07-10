-- Turn on foreign key enforcement in SQLite so our tables respect each other's rules
PRAGMA foreign_keys = ON;

-- Drop tables if we ever need to reset the database from scratch
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- 1. THE CUSTOMERS TABLE
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    country TEXT NOT NULL
);

-- 2. THE PRODUCTS TABLE
CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price REAL NOT NULL,
    -- Ensure we never accidentally log a negative price
    CHECK (unit_price >= 0) 
);

-- 3. THE TRANSACTIONS TABLE
CREATE TABLE transactions (
    invoice_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    customer_id TEXT,
    quantity INTEGER NOT NULL,
    transaction_date TEXT NOT NULL, 
    
    -- A single invoice can have multiple products, so the primary key is a combination of both
    PRIMARY KEY (invoice_id, product_id),
    
    -- Link to the customers table
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE SET NULL,
    
    -- Link to the products table
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 4. PERFORMANCE INDEXES
-- These act like a table of contents for a book, making our analytical queries run lightning fast
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
CREATE INDEX idx_transactions_customer ON transactions(customer_id);
CREATE INDEX idx_transactions_product ON transactions(product_id);