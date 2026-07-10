SELECT 
    t1.product_id AS item_a_id,
    p1.description AS item_a_name,
    t2.product_id AS item_b_id,
    p2.description AS item_b_name,
    -- Count how many times these two products share the same invoice
    COUNT(*) AS times_bought_together
FROM transactions t1
-- Join the table to itself on the exact same invoice
INNER JOIN transactions t2 ON t1.invoice_id = t2.invoice_id
-- Crucial rule: guarantees unique pairings and avoids self-matching
INNER JOIN products p1 ON t1.product_id = p1.product_id
INNER JOIN products p2 ON t2.product_id = p2.product_id
WHERE t1.product_id < t2.product_id
  AND t1.quantity > 0 
  AND t2.quantity > 0
GROUP BY t1.product_id, item_a_name, t2.product_id, item_b_name
-- Order by the most frequent bundles down to the least frequent
ORDER BY times_bought_together DESC
-- Show just the top 10 strongest item relationships
LIMIT 10;