/*
Performance & Optimization Checks
Purpose: Simulate slow checkout queries and analyze index gaps.
*/

-- 1. Identify query plan for searching orders by large date ranges and statuses
-- Expected output: Full table scan warning if no composite index exists on (status, created_at)
EXPLAIN FORMAT=JSON 
SELECT o.id, u.username, o.total, p.transaction_id
FROM orders o
JOIN users u ON o.user_id = u.id
JOIN payments p ON o.id = p.order_id
WHERE o.status = 'pending' 
  AND o.created_at BETWEEN '2023-01-01' AND '2023-12-31';

-- 2. Heavy aggregation on unindexed columns 
-- Finding highest spending users.
EXPLAIN ANALYZE
SELECT o.user_id, SUM(o.total) as lifetime_value, COUNT(o.id) as total_orders
FROM orders o
JOIN payments p ON o.id = p.order_id
WHERE p.status = 'success'
GROUP BY o.user_id
ORDER BY lifetime_value DESC
LIMIT 10;

-- 3. Find large unindexed joins
EXPLAIN
SELECT p.name, sum(i.stock) 
FROM products p
JOIN inventory i ON p.id = i.product_id
GROUP BY p.name;
