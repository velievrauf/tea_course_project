import psycopg2
from faker import Faker
import random
import os
import logging
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv('DB_HOST', 'db') 
DB_NAME = os.getenv('DB_NAME')      
DB_USER = os.getenv('DB_USER')      
DB_PASS = os.getenv('DB_PASSWORD') 

if not DB_PASS:
    logging.error("CRITICAL ERROR: Database password not found in environment variables!")
    exit(1)

logging.basicConfig(level=logging.INFO)
fake = Faker('ru_RU')

def get_connection():
    return psycopg2.connect(
        host=DB_HOST, 
        database=DB_NAME, 
        user=DB_USER, 
        password=DB_PASS
    )

def generate_data():
    conn = get_connection()
    cur = conn.cursor()
    
    print(f"--- START GENERATION IN DATABASE: {DB_NAME} ---")

    print("1. Generating 1000 Customers...")
    cust_data = []
    for _ in range(1000):
        cust_data.append((fake.name(), fake.unique.email(), fake.phone_number()[:20], True))
    cur.executemany("INSERT INTO customers (name, email, phone, is_active) VALUES (%s, %s, %s, %s)", cust_data)
    conn.commit()

    print("2. Generating 50 Employees...")
    emp_data = []
    positions = ['Менеджер по продажам', 'Кладовщик', 'Старший продавец', 'Администратор', 'Курьер']
    for _ in range(50):
        emp_data.append((
            fake.name(),
            random.choice(positions),
            fake.date_between(start_date='-5y', end_date='today'),
            random.randint(45000, 120000),
            fake.unique.email()
        ))
    cur.executemany("INSERT INTO employees (name, position, hire_date, salary, email) VALUES (%s, %s, %s, %s, %s)", emp_data)
    conn.commit()

    print("3. Generating Categories and Types...")
    cats = ['Зелёный чай', 'Чёрный чай', 'Улун', 'Пуэр', 'Белый чай', 'Травяной сбор', 'Чайники', 'Чашки']
    cat_ids = []
    for c in cats:
        cur.execute("INSERT INTO productcategories (name, description) VALUES (%s, %s) RETURNING category_id", (c, fake.sentence()))
        cat_ids.append(cur.fetchone()[0])

    types = ['Крупнолистовой', 'Пакетированный', 'Прессованный', 'Элитный', 'С добавками']
    type_ids = []
    for t in types:
        cur.execute("INSERT INTO producttypes (name, origin_country, harvest_year) VALUES (%s, %s, %s) RETURNING type_id", 
                    (t, fake.country()[:50], random.randint(2021, 2024)))
        type_ids.append(cur.fetchone()[0])
    conn.commit()

    print("4. Generating 600 Products...")
    cur.executemany(
        "INSERT INTO products (name, price, description, type_id, category_id) VALUES (%s, %s, %s, %s, %s)",
        [(f"{fake.word().title()} чай", round(random.uniform(200, 5000), 2), fake.text(50), random.choice(type_ids), random.choice(cat_ids)) for _ in range(600)]
    )
    conn.commit()

    cur.execute("SELECT product_id FROM products")
    prod_ids = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT customer_id FROM customers")
    cust_ids = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT employee_id FROM employees")
    emp_ids = [r[0] for r in cur.fetchall()]

    print("5. Filling Inventory...")
    cur.executemany(
        "INSERT INTO inventory (product_id, quantity_available, location) VALUES (%s, %s, %s)",
        [(pid, random.randint(0, 1000), 'Главный склад') for pid in prod_ids]
    )

    print("6. Generating 500 Supplies...")
    cur.executemany(
        "INSERT INTO supplies (supplier_name, supply_date, product_id, quantity, cost) VALUES (%s, %s, %s, %s, %s)",
        [(fake.company(), fake.date_this_year(), random.choice(prod_ids), random.randint(50, 200), random.randint(5000, 50000)) for _ in range(500)]
    )
    conn.commit()

    print("7. Generating 2000 Orders and 7000+ Items...")
    statuses = ['new', 'paid', 'shipped', 'cancelled']
    for _ in range(2000):
        cur.execute(
            "INSERT INTO orders (customer_id, order_date, total_amount, status, employee_id) VALUES (%s, %s, %s, %s, %s) RETURNING order_id",
            (random.choice(cust_ids), fake.date_between(start_date='-1y', end_date='today'), 0, random.choice(statuses), random.choice(emp_ids))
        )
        oid = cur.fetchone()[0]
        
        items_count = random.randint(3, 6)
        total_order_sum = 0
        for _ in range(items_count):
            pid = random.choice(prod_ids)
            qty = random.randint(1, 4)
            price = random.randint(300, 3000)
            sub = qty * price
            total_order_sum += sub
            cur.execute(
                "INSERT INTO orderitems (order_id, product_id, quantity, price_per_unit, subtotal) VALUES (%s, %s, %s, %s, %s)",
                (oid, pid, qty, price, sub)
            )
        
        cur.execute("UPDATE orders SET total_amount = %s WHERE order_id = %s", (total_order_sum, oid))
    conn.commit()

    print("8. Generating 1000 Reviews...")
    cur.executemany(
        "INSERT INTO reviews (product_id, customer_id, rating, comment, is_complaint) VALUES (%s, %s, %s, %s, %s)",
        [(random.choice(prod_ids), random.choice(cust_ids), random.randint(1, 5), fake.sentence(), random.random() < 0.1) for _ in range(1000)]
    )
    conn.commit()

    cur.close()
    conn.close()
    print("--- SUCCESS: ALL TABLES FILLED ---")

if __name__ == "__main__":
    generate_data()