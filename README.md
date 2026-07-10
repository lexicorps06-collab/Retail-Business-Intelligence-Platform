# 📊 Enterprise Retail Analytics & Performance Platform

An end-to-end data engineering and analytics pipeline that transforms raw, unorganized retail transaction records into a clean, normalized relational database tier, executes complex analytical business intelligence queries, and serves interactive insights via a local web application.

---

## 🏗️ System Architecture

The project is structured around an industry-standard data warehousing architecture:
1. **Data Ingestion Tier (`src/etl_pipeline.py`)**: A Python-driven ETL engine that automatically instantiates the database, generates millions of data points mimicking real-world consumer behavior (including returns and guest checkouts), cleans anomalies, and loads records.
2. **Storage Tier (`db/retail_warehouse.db`)**: An optimized SQLite database modeled in **Third Normal Form (3NF)** to maximize data integrity and eliminate redundancies.
3. **Analytics Tier (`queries/`)**: A dedicated library of production-ready SQL scripts leveraging advanced window functions, common table expressions (CTEs), and self-joins.
4. **Presentation Tier (`src/app.py`)**: A dynamic, interactive web dashboard built with Streamlit allowing end-users to slice metrics by region instantly.

---

## 🗄️ Database Schema Design

The data model breaks a flat transactional layout into normalized tables, using performance-optimized index structures:

* **`customers`** (Dimension Table)
  * `customer_id` (TEXT, PRIMARY KEY)
  * `country` (TEXT)
* **`products`** (Dimension Table)
  * `product_id` (TEXT, PRIMARY KEY)
  * `description` (TEXT)
  * `category` (TEXT)
  * `unit_price` (REAL)
* **`transactions`** (Fact Table)
  * `invoice_id` (TEXT)
  * `product_id` (TEXT, FOREIGN KEY)
  * `customer_id` (TEXT, FOREIGN KEY)
  * `quantity` (INTEGER)
  * `transaction_date` (TEXT)
  * *Composite Primary Key*: (`invoice_id`, `product_id`)

---

## 📈 Key Analytical Capabilities

The analytics layer contains pre-built SQL scripts to answer business-critical questions:
* **`01_monthly_revenue.sql`**: Aggregates gross financial revenue and volume trends across a chronological timeline.
* **`02_top_products.sql`**: Strips out cancellations to reveal the top 10 inventory drivers ranking by gross revenue.
* **`03_rfm_segmentation.sql`**: Employs statistical window function quantiles (`NTILE(5)`) to segment users based on Recency, Frequency, and Monetary spend patterns.
* **`04_market_basket.sql`**: Performs a non-equi self-join on transactional data to discover item co-occurrence, isolating identical pairs to pinpoint high-probability product bundling options.
* **`05_mom_growth.sql`**: Uses the analytical `LAG()` window function to track strict month-over-month company growth rates.
* **`06_regional_aov.sql`**: Examines Average Order Value patterns across global regions.

---

## 🚀 Execution & Deployment Guide

To run this platform from scratch on a clean machine:

### 1. Initialize Pipeline & Ingest Data
Run the core ETL script to read the schema blueprint, construct the database, and load data:
```bash
python src/etl_pipeline.py