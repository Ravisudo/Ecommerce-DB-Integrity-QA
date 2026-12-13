/*
E-commerce Database Integrity Checks
Purpose: 15+ SQL scripts to identify state inconsistencies, referential integrity breaches, and logical data anomalies.
*/

-- =======================================================
-- 1. REFERENTIAL INTEGRITY & STATE INCONSISTENCIES
-- =======================================================

-- Query 1: Find Orphaned Orders (Orders stuck in shipped/confirmed but no payment record)
SELECT o.id AS order_id, o.status, o.total
FROM orders o
LEFT JOIN payments p ON o.id = p.order_id
WHERE p.id IS NULL 
  AND o.status IN ('confirmed', 'shipped', 'delivered');

-- Query 2: Find Duplicate Transactions (Orders that have been charged more than once)
SELECT order_id, COUNT(*) as payment_count, SUM(amount) as total_charged
FROM payments
GROUP BY order_id
HAVING COUNT(*) > 1;

-- Query 3: Negative Inventory Check (Warehouse stock dipped below 0)
SELECT product_id, stock, warehouse_location
FROM inventory
WHERE stock < 0;

-- Query 4: UI Price vs DB Execution Mismatch
-- Confirms if the order total matches the sum of individual purchased items.
SELECT o.id AS order_id, o.total AS logged_order_total, SUM(oi.price_at_purchase * oi.quantity) AS calculated_items_total
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, o.total
HAVING abs(logged_order_total - calculated_items_total) > 0.01;

-- Query 5: Abandoned Cart or Pending Payment timeout logic
-- Orders that have been 'pending' for more than 7 days but have items locked.
SELECT o.id, o.created_at, o.status 
FROM orders o
WHERE o.status = 'pending' 
  AND o.created_at < NOW() - INTERVAL 7 DAY;

-- =======================================================
-- 2. DATA QUALITY & CONSTRAINT TESTS
-- =======================================================

-- Query 6: NULL in Required fields for Shipped items
SELECT id, user_id, status 
FROM orders 
WHERE shipping_address IS NULL 
  AND status IN ('shipped', 'delivered');

-- Query 7: Deleted users with active pending orders
SELECT u.id AS user_id, u.status AS user_status, o.id AS order_id, o.status AS order_status
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE u.status = 'deleted' AND o.status NOT IN ('cancelled', 'delivered');

-- Query 8: Find payments that succeeded but order status is still pending / cancelled
SELECT p.order_id, p.status AS payment_status, o.status AS order_status
FROM payments p
JOIN orders o ON p.order_id = o.id
WHERE p.status = 'success' AND o.status IN ('pending', 'cancelled');

-- Query 9: User Registration Anomaly - Future timestamps
SELECT id, username, created_at 
FROM users 
WHERE created_at > NOW();

-- Query 10: Suspended users attempting purchases
SELECT u.id, u.username, o.id as order_id, o.created_at
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE u.status = 'suspended';

-- =======================================================
-- 3. PRODUCT & INVENTORY ANOMALIES
-- =======================================================

-- Query 11: Active Products with no inventory record
SELECT p.id, p.name 
FROM products p
LEFT JOIN inventory i ON p.id = i.product_id
WHERE p.is_active = TRUE AND i.product_id IS NULL;

-- Query 12: Invalid product category mapping (if expecting enum-like logic)
SELECT id, category 
FROM products 
WHERE category NOT IN ('Electronics', 'Clothing', 'Home', 'Toys', 'Sports');

-- Query 13: Extremely high quantity in single order item (potential bot/error)
SELECT order_id, product_id, quantity 
FROM order_items 
WHERE quantity > 50;

-- Query 14: Products where the price significantly dropped (fraud check)
-- Compares current product price against what was historically charged.
SELECT oi.order_id, p.id, p.name, p.price AS current_price, oi.price_at_purchase
FROM order_items oi
JOIN products p ON oi.product_id = p.id
WHERE p.price < oi.price_at_purchase * 0.5;

-- Query 15: Find overlapping checkout issues where a payment is successful, 
-- but inventory was 0 at the time. (Requires complex historical lookup or basic logic)
SELECT o.id AS order_id, oi.product_id, i.stock 
FROM orders o 
JOIN order_items oi ON o.id = oi.order_id
JOIN inventory i ON oi.product_id = i.product_id
JOIN payments p ON o.id = p.order_id
WHERE p.status = 'success' AND i.stock <= 0;
