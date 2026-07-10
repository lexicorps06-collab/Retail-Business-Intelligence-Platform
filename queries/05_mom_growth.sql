WITH MonthlyTotals AS (
    SELECT 
        strftime('%Y-%m', t.transaction_date) AS order_month,
        ROUND(SUM(t.quantity * p.unit_price), 2) AS current_month_revenue
    FROM transactions t
    INNER JOIN products p ON t.product_id = p.product_id
    GROUP BY order_month
)
SELECT 
    order_month,
    current_month_revenue,
    -- LAG(..., 1) fetches the value from 1 row prior based on the chronological order
    LAG(current_month_revenue, 1) OVER (ORDER BY order_month) AS previous_month_revenue,
    -- Calculate percentage change: ((Current - Previous) / Previous) * 100
    ROUND(
        ((current_month_revenue - LAG(current_month_revenue, 1) OVER (ORDER BY order_month)) / 
        LAG(current_month_revenue, 1) OVER (ORDER BY order_month)) * 100, 2
    ) AS mom_growth_rate_pct
FROM MonthlyTotals
ORDER BY order_month ASC;