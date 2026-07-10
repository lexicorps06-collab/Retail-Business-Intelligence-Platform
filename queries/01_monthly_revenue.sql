SELECT 
    -- Extract just the Year and Month (YYYY-MM) from the full timestamp
    strftime('%Y-%m', t.transaction_date) AS order_month,
    
    -- Count the number of unique orders placed this month
    COUNT(DISTINCT t.invoice_id) AS total_orders,
    
    -- Sum up the total items sold (excluding returns if we just want gross items)
    SUM(t.quantity) AS total_items_sold,
    
    -- Multiply quantity by unit price and round to 2 decimal places for gross revenue
    ROUND(SUM(t.quantity * p.unit_price), 2) AS gross_revenue
FROM transactions t
-- Connect transactions to products using the product_id column
INNER JOIN products p ON t.product_id = p.product_id
-- Group the records so they combine neatly into one row per month
GROUP BY order_month
-- Order chronological from oldest month to newest month
ORDER BY order_month ASC;