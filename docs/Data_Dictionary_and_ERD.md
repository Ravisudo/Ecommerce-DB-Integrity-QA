# Data Dictionary & Entity Relationship Diagram

## Schema Overview
This mock database simulates the core operations of a modern, multi-regional e-commerce platform. It features referential integrity mappings across 6 structured relational tables.

## ERD (Mermaid representation)

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    PRODUCTS ||--o| INVENTORY : "has stock in"
    PRODUCTS ||--o{ ORDER_ITEMS : "included in"
    ORDERS ||--|{ ORDER_ITEMS : contains
    ORDERS ||--o| PAYMENTS : "paid via"

    USERS {
        int id PK
        string username
        string email
        timestamp created_at
        enum status "active, suspended, deleted"
    }
    
    PRODUCTS {
        int id PK
        string name
        text description
        decimal price
        string category
        boolean is_active
    }
    
    INVENTORY {
        int product_id PK, FK
        int stock
        string warehouse_location
        timestamp last_updated
    }

    ORDERS {
        int id PK
        int user_id FK
        decimal total
        enum status "pending, confirmed, shipped, delivered, cancelled"
        text shipping_address
        timestamp created_at
    }

    ORDER_ITEMS {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal price_at_purchase
    }

    PAYMENTS {
        int id PK
        int order_id FK
        decimal amount
        enum payment_method
        enum status "success, failed, pending, refunded"
        string transaction_id
        timestamp processed_at
    }
```

## Table Formats

### `users`
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INT | PK, Auto Increment | Unique user identifier |
| username | VARCHAR(50) | NOT NULL | User's display name |
| email | VARCHAR(100) | UNIQUE, NOT NULL | Login credentials |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Registration date |
| status | ENUM | DEFAULT 'active' | Account status control |

### `products`
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INT | PK, Auto Increment | Product SKU reference |
| name | VARCHAR(255) | NOT NULL | Item name |
| price | DECIMAL(10,2) | NOT NULL | Base catalog price |
| category | VARCHAR(100) | NULL | Item categorization |
| is_active | BOOLEAN | DEFAULT TRUE | Soft delete toggle |

### `orders`
| Column | Type | Constraints | Description |
|---|---|---|---|
| id | INT | PK, Auto Increment | Order number |
| user_id | INT | FK -> users.id (RESTRICT) | Buyer |
| total | DECIMAL(10,2) | NOT NULL | Grand order total (Sum of items) |
| status | ENUM | DEFAULT 'pending' | Fulfillment lifecycle state |
| shipping_address | TEXT | NULL | Shipping destination |
