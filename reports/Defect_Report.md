# Backend Data Integrity Defect Report

## Executive Summary
During the DB Integrity Validation testing phase, SQL constraint/JOIN analysis discovered critical flaws in the transition logic between the Cart, Payment Webhooks, and Inventory decrements. 

> [!WARNING] 
> Total Defects found: 15+  
> Critical Findings: Financial loss due to ghost orders and duplicate payment processing.

---

## 🔥 High Priority & Severity Defects

### 1. BUG-01: Orphaned Orders (Silent Success)
- **Priority:** P1 (Critical) | **Severity:** S1 (Blocker)
- **Description:** Orders are being marked as `confirmed` or `shipped` in the `orders` table, but a corresponding `success` record does not exist in the `payments` table. This means goods are leaving the warehouse without actual payment clearance.
- **SQL Evidence:**
  ```sql
  SELECT o.id AS order_id, o.status, o.total
  FROM orders o
  LEFT JOIN payments p ON o.id = p.order_id
  WHERE p.id IS NULL AND o.status IN ('confirmed', 'shipped', 'delivered');
  ```
- **Impact:** Lost revenue. 

### 2. BUG-02: Negative Inventory Leak
- **Priority:** P1 (Critical) | **Severity:** S2 (High)
- **Description:** Concurrent checkout events are bypassing application-layer race conditions, causing `inventory.stock` to drop below zero. There is no `CHECK (stock >= 0)` constraint enforced at the Database level.
- **SQL Evidence:**
  ```sql
  SELECT product_id, stock, warehouse_location
  FROM inventory
  WHERE stock < 0;
  ```
- **Impact:** Overselling products we do not have in stock. Requires manual customer refunds and apologies.

### 3. BUG-03: Duplicate Payments
- **Priority:** P2 (High) | **Severity:** S1 (Critical)
- **Description:** The `payments` table contains multiple successful transactions mapped to identical `order_id`s, lacking proper idempotency constraints.
- **SQL Evidence:**
  ```sql
  SELECT order_id, COUNT(*) as payment_count, SUM(amount) as total_charged
  FROM payments
  GROUP BY order_id
  HAVING COUNT(*) > 1;
  ```
- **Impact:** Major customer dissatisfaction, high risk of credit card chargeback fees.

---

## 🟡 Medium / Low Priority Defects

### 4. BUG-04: Order Totals vs Line Item Mismatches
- **Priority:** P3 (Medium) | **Severity:** S2 (High)
- **Description:** The recorded `orders.total` differs from the sum of the individual `order_items` (Qty * Price_At_Purchase). Occasional phantom discounts are appearing.
- **Root Cause Hypothesis:** The UI calculates cart total and sends it directly in the API payload, rather than the Backend calculating the source-of-truth total based on individual items.

### 5. BUG-05: Missing Shipping Details on Dispatched Freight
- **Priority:** P3 (Medium) | **Severity:** S3 (Medium)
- **Description:** Orders are transitioning to `shipped` state with a `NULL` `shipping_address`. The DB lacks a trigger or UI validation enforcing this constraint.
