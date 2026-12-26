import sqlite3
import pandas as pd
import streamlit as st

# 1. Page Configuration Setup
st.set_page_config(
    page_title="Retail Performance Suite",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Database Helper Function
def get_db_connection():
    return sqlite3.connect("db/retail_warehouse.db")

# 3. Main Dashboard Title
st.title("📊 Retail Analytics & Performance Suite")
st.markdown("This interactive dashboard reads live data straight from our 3NF SQLite database tier.")
st.markdown("---")

# 4. Sidebar Filter Interface
st.sidebar.header("Data Filter Management")

# Fetch unique countries from the database to populate the dropdown menu dynamically
conn = get_db_connection()
country_list = pd.read_sql_query("SELECT DISTINCT country FROM customers ORDER BY country ASC;", conn)['country'].tolist()
conn.close()

# Add an "All Regions" option to the top of the list
selected_country = st.sidebar.selectbox("Target Regional Demography", ["All Regions"] + country_list)

# 5. Core SQL Logic Based on Filter Selection
conn = get_db_connection()

# Adjust the SQL query WHERE clause dynamically based on the sidebar selection
if selected_country == "All Regions":
    where_clause = "WHERE t.quantity > 0"
    params = []
else:
    where_clause = "WHERE c.country = ? AND t.quantity > 0"
    params = [selected_country]

# Guest checkouts have no customer record, so customers are LEFT JOINed below.
# An INNER JOIN would silently drop guest sales from the "All Regions" totals.

# Main Summary KPI Query
kpi_query = f"""
SELECT 
    COUNT(DISTINCT t.invoice_id) AS total_orders,
    SUM(t.quantity) AS total_units_sold,
    ROUND(SUM(t.quantity * p.unit_price), 2) AS gross_sales
FROM transactions t
INNER JOIN products p ON t.product_id = p.product_id
LEFT JOIN customers c ON t.customer_id = c.customer_id
{where_clause};
"""
df_kpis = pd.read_sql_query(kpi_query, conn, params=params)

# 6. Display KPI Metric Cards
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Total Unique Invoices", value=f"{df_kpis['total_orders'].iloc[0]:,}")
with col2:
    st.metric(label="Total Units Volume Sold", value=f"{df_kpis['total_units_sold'].iloc[0]:,}")
with col3:
    st.metric(label="Total Gross Revenue Generated", value=f"${df_kpis['gross_sales'].iloc[0]:,.2f}")

st.caption("Guest checkouts have no country, so they count in All Regions but not in any single region.")

st.markdown("---")

# 7. Sub-Section: Best-Selling Product Breakdown
st.subheader("🏆 Top 10 Revenue-Driving Inventory Items")

top_products_query = f"""
SELECT 
    t.product_id AS [Product ID],
    p.description AS [Item Name],
    p.category AS [Category],
    SUM(t.quantity) AS [Total Volume Sold],
    ROUND(SUM(t.quantity * p.unit_price), 2) AS [Total Revenue ($)]
FROM transactions t
INNER JOIN products p ON t.product_id = p.product_id
LEFT JOIN customers c ON t.customer_id = c.customer_id
{where_clause}
GROUP BY t.product_id, p.description, p.category
ORDER BY [Total Revenue ($)] DESC
LIMIT 10;
"""
df_top_products = pd.read_sql_query(top_products_query, conn, params=params)
st.dataframe(df_top_products)

# 8. Sub-Section: Market Basket Quick-View
st.markdown("---")
st.subheader("🛒 Bundle Cross-Sell Analyzer (Market Basket Discovery)")
st.caption("These pairs of products are most frequently purchased together inside the same transaction across all records.")

# Re-read the market basket query file we saved earlier
with open("queries/04_market_basket.sql", "r") as f:
    basket_sql = f.read()
df_basket = pd.read_sql_query(basket_sql, conn)

st.table(df_basket)

conn.close()
