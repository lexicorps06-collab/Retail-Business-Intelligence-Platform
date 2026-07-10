SELECT 
    c.country,
    COUNT(DISTINCT t.invoice_id) AS total_invoices,
    ROUND(SUM(t.quantity * p.unit_price), 2) AS total_regional_revenue,
    -- AOV = Total Revenue divided by Total Unique Invoices
    ROUND(SUM(t.quantity * p.unit_price) / COUNT(DISTINCT t.invoice_id), 2) AS average_order_value
FROM transactions t
INNER JOIN products p ON t.product_id = p.product_id
INNER JOIN customers c ON t.customer_id = c.customer_id
WHERE t.quantity > 0 -- Ignore cancellations to see standard order values
GROUP BY c.country
ORDER BY average_order_value DESC;