import mysql.connector
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="ecommerce_user",
        password="password123",
        database="ecommerce_db"
    )

def generate_users(cursor, num_users=100):
    users = []
    for _ in range(num_users):
        status = random.choices(['active', 'suspended', 'deleted'], weights=[0.85, 0.1, 0.05])[0]
        users.append((
            fake.user_name()[:50],
            fake.unique.email()[:100],
            fake.date_time_between(start_date='-2y', end_date='now'),
            status
        ))
    cursor.executemany(
        "INSERT INTO users (username, email, created_at, status) VALUES (%s, %s, %s, %s)",
        users
    )
    return cursor.lastrowid - num_users + 1, cursor.lastrowid

def generate_products_and_inventory(cursor, num_products=50):
    products = []
    categories = ['Electronics', 'Clothing', 'Home', 'Toys', 'Sports']
    for _ in range(num_products):
        products.append((
            fake.catch_phrase()[:255],
            fake.text()[:500],
            round(random.uniform(10.0, 500.0), 2),
            random.choice(categories),
            random.choice([True, False])
        ))
    cursor.executemany(
        "INSERT INTO products (name, description, price, category, is_active) VALUES (%s, %s, %s, %s, %s)",
        products
    )
    first_pid = cursor.lastrowid - num_products + 1
    last_pid = cursor.lastrowid

    inventory = []
    for pid in range(first_pid, last_pid + 1):
        stock = random.randint(10, 100)
        # BUG INJECTION: Negative inventory
        if random.random() < 0.05:  # 5% chance of negative stock
            stock = random.randint(-20, -1)
            
        inventory.append((
            pid,
            stock,
            fake.city()[:50],
            fake.date_time_between(start_date='-1y', end_date='now')
        ))
    cursor.executemany(
        "INSERT INTO inventory (product_id, stock, warehouse_location, last_updated) VALUES (%s, %s, %s, %s)",
        inventory
    )
    return first_pid, last_pid

def get_actual_prices(cursor, product_ids):
    cursor.execute(f"SELECT id, price FROM products WHERE id IN ({','.join(map(str, product_ids))})")
    return {row[0]: row[1] for row in cursor.fetchall()}

def generate_orders_and_payments(cursor, first_uid, last_uid, first_pid, last_pid, num_orders=300):
    orders = []
    order_items = []
    payments = []
    
    product_prices = get_actual_prices(cursor, list(range(first_pid, last_pid + 1)))
    
    for _ in range(num_orders):
        user_id = random.randint(first_uid, last_uid)
        status = random.choices(['pending', 'confirmed', 'shipped', 'delivered', 'cancelled'])[0]
        
        # Determine items
        num_items = random.randint(1, 5)
        items = []
        total_calculated = 0
        for _ in range(num_items):
            pid = random.randint(first_pid, last_pid)
            qty = random.randint(1, 3)
            price_hist = product_prices.get(pid, 20.0)
            items.append((pid, qty, price_hist))
            total_calculated += price_hist * qty
            
        # BUG INJECTION: Price Mismatch (UI vs DB) -> Order total != sum of items
        final_total = total_calculated
        if random.random() < 0.05:
            final_total = total_calculated - round(random.uniform(5.0, 20.0), 2)
            
        # BUG INJECTION: NULL in required fields -> missing shipping address for shipped/confirmed
        shipping_address = fake.address()
        if status in ['confirmed', 'shipped'] and random.random() < 0.05:
            shipping_address = None
            
        orders.append((
            user_id,
            final_total,
            status,
            shipping_address,
            fake.date_time_between(start_date='-1y', end_date='now')
        ))

    # Insert Orders
    cursor.executemany(
        "INSERT INTO orders (user_id, total, status, shipping_address, created_at) VALUES (%s, %s, %s, %s, %s)",
        orders
    )
    first_oid = cursor.lastrowid - num_orders + 1
    last_oid = cursor.lastrowid

    # Need to map items and payments back to the order IDs
    # Since we can't easily retrieve consecutive auto_increments reliably in all systems, we assume contiguous for this mock
    
    for idx, oid in enumerate(range(first_oid, last_oid + 1)):
        # Calculate items for this order (we could have stored them, but we'll recreate items simply to match total loosely, or just use our loop)
        # Wait, I need to use the exact items generated above. Let's rebuild the loop based on the order index.
        pass

    # A better way: Let's do it individually to keep reference, or restructure.
    # Restructuring for correctness:
    cursor.execute("SELECT id, total, status FROM orders WHERE id >= %s", (first_oid,))
    inserted_orders = cursor.fetchall()
    
    for oid, total, status in inserted_orders:
        num_items = random.randint(1, 5)
        for _ in range(num_items):
            pid = random.randint(first_pid, last_pid)
            qty = random.randint(1, 3)
            # Use random slightly off price if I want more realistic anomalies, but I injected total anomaly above.
            order_items.append((oid, pid, qty, float(product_prices[pid])))
        
        # Payment generation
        # BUG INJECTION: Orphaned orders -> order is confirmed/shipped but payment is missing
        if status in ['confirmed', 'shipped', 'delivered'] and random.random() < 0.05:
            continue # Skip inserting payment
            
        # Standard payment
        payment_amount = total
        # BUG INJECTION: Duplicate transactions -> 5% chance of logging payment twice
        num_payments = 2 if random.random() < 0.05 else 1
        
        for _ in range(num_payments):
            payments.append((
                oid,
                payment_amount,
                random.choice(['credit_card', 'paypal', 'bank_transfer']),
                'success' if status in ['confirmed', 'shipped', 'delivered'] else 'pending',
                fake.uuid4()[:100],
                fake.date_time_between(start_date='-1y', end_date='now')
            ))

    cursor.executemany(
        "INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES (%s, %s, %s, %s)",
        order_items
    )
    cursor.executemany(
        "INSERT INTO payments (order_id, amount, payment_method, status, transaction_id, processed_at) VALUES (%s, %s, %s, %s, %s, %s)",
        payments
    )

def main():
    print("Connecting to database...")
    db = get_db_connection()
    cursor = db.cursor()
    
    try:
        print("Generating Users...")
        first_uid, last_uid = generate_users(cursor, 150)
        
        print("Generating Products & Inventory...")
        first_pid, last_pid = generate_products_and_inventory(cursor, 80)
        
        print("Generating Orders, Items, & Payments (Injecting Bugs)...")
        generate_orders_and_payments(cursor, first_uid, last_uid, first_pid, last_pid, 500)
        
        db.commit()
        print("Test data generation complete. Intentionally flawed dataset injected.")
        
    except Exception as e:
        db.rollback()
        print(f"Error occurred: {e}")
    finally:
        cursor.close()
        db.close()

if __name__ == "__main__":
    main()
