import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def run_analysis_and_visualize():
    db_path = "db/retail_warehouse.db"
    
    # Ensure the notebooks directory exists so saving charts won't crash
    os.makedirs("notebooks", exist_ok=True)
    
    print("[INFO] Connecting to database and reading SQL files...")
    # Connect directly to our SQLite database
    conn = sqlite3.connect(db_path)
    
    # Configure global styling for modern, clean charts
    sns.set_theme(style="whitegrid")
    
    # -----------------------------------------------------------------
    # CHART 1: Monthly Revenue Trend (Line Chart)
    # -----------------------------------------------------------------
    print("[INFO] Processing Chart 1: Monthly Revenue Trend...")
    # Read the query we saved in Phase 3
    with open("queries/01_monthly_revenue.sql", "r") as f:
        revenue_query = f.read()
        
    df_revenue = pd.read_sql_query(revenue_query, conn)
    
    # Initialize a clean canvas for the plot
    plt.figure(figsize=(10, 5))
    
    # Draw a smooth line chart with markers on each data point
    sns.lineplot(
        data=df_revenue, 
        x='order_month', 
        y='gross_revenue', 
        marker='o', 
        linewidth=2.5, 
        color='#1f77b4'
    )
    
    # Add clear business context titles and labels
    plt.title("Gross Monthly Revenue Performance Timeline", fontsize=14, pad=15, weight='bold')
    plt.xlabel("Timeline Month (YYYY-MM)", fontsize=11, labelpad=10)
    plt.ylabel("Gross Revenue Attained ($)", fontsize=11, labelpad=10)
    plt.xticks(rotation=45) # Tilt x-axis text so dates don't overlap
    plt.tight_layout()     # Crop margins cleanly
    
    # Save the output image into the notebooks directory
    plt.savefig("notebooks/monthly_revenue_trend.png", dpi=300)
    plt.close()
    print(" -> Saved: notebooks/monthly_revenue_trend.png")

    # -----------------------------------------------------------------
    # CHART 2: Top 10 Products by Revenue (Horizontal Bar Chart)
    # -----------------------------------------------------------------
    print("[INFO] Processing Chart 2: Top 10 Best-Selling Products...")
    # Read the product query we saved in Phase 3
    with open("queries/02_top_products.sql", "r") as f:
        products_query = f.read()
        
    df_products = pd.read_sql_query(products_query, conn)
    
    plt.figure(figsize=(10, 6))
    
    # Draw a horizontal bar chart (y=product names, x=revenue)
    # Horizontal bars are much easier to read when names are long!
    sns.barplot(
        data=df_products, 
        x='total_revenue', 
        y='product_name', 
        hue='category', # Color-code the bars by product category
        palette='viridis',
        dodge=False
    )
    
    plt.title("Top 10 Inventory Drivers by Aggregate Gross Revenue", fontsize=14, pad=15, weight='bold')
    plt.xlabel("Total Generated Revenue ($)", fontsize=11, labelpad=10)
    plt.ylabel("Product Description", fontsize=11, labelpad=10)
    plt.legend(title="Inventory Category", loc="lower right")
    plt.tight_layout()
    
    plt.savefig("notebooks/top_products_revenue.png", dpi=300)
    plt.close()
    print(" -> Saved: notebooks/top_products_revenue.png")
    
    # Close database connection
    conn.close()
    print("\n[SUCCESS] Graphics generation complete! Check your /notebooks folder.")

if __name__ == "__main__":
    run_analysis_and_visualize()