-- Step 1: Calculate raw metrics for every single customer
WITH CustomerRawMetrics AS (
    SELECT 
        t.customer_id,
        -- Find the date of their latest order
        MAX(t.transaction_date) AS last_purchase_date,
        -- Count how many unique invoices they have
        COUNT(DISTINCT t.invoice_id) AS total_orders,
        -- Calculate total spend
        SUM(t.quantity * p.unit_price) AS total_spend
    FROM transactions t
    INNER JOIN products p ON t.product_id = p.product_id
    -- Only look at valid customer accounts and ignore returns for this model
    WHERE t.customer_id IS NOT NULL AND t.quantity > 0
    GROUP BY t.customer_id
),

-- Step 2: Convert the last purchase date into "days passed"
CustomerRFMData AS (
    SELECT 
        customer_id,
        -- Subtract their last purchase date from the most recent date in the whole database
        ROUND(julianday((SELECT MAX(transaction_date) FROM transactions)) - julianday(last_purchase_date), 0) AS days_since_last_purchase,
        total_orders,
        total_spend
    FROM CustomerRawMetrics
)

-- Step 3: Grade them on a scale of 1 to 5 using NTILE
SELECT 
    customer_id,
    days_since_last_purchase,
    total_orders,
    total_spend,
    -- NTILE(5) breaks data into 5 equal buckets. 
    -- For Recency, a smaller number of days is better, so we ORDER BY days ASC
    NTILE(5) OVER (ORDER BY days_since_last_purchase ASC) AS recency_score,
    -- For Frequency, more orders are better, so we ORDER BY total_orders DESC
    NTILE(5) OVER (ORDER BY total_orders DESC) AS frequency_score,
    -- For Monetary, more spend is better, so we ORDER BY total_spend DESC
    NTILE(5) OVER (ORDER BY total_spend DESC) AS monetary_score
FROM CustomerRFMData
ORDER BY total_spend DESC;