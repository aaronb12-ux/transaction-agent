import sqlite3, random
from datetime import datetime, timedelta

random.seed(42)
now = datetime.now()

conn = sqlite3.connect("bank.db")
c = conn.cursor()
c.executescript("""
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS transactions;
CREATE TABLE customers (
    id INTEGER PRIMARY KEY, name TEXT, country TEXT, risk_rating TEXT);
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER, amount REAL, country TEXT, timestamp TEXT);
""")

#creating 30 normal customers

for i in range(1, 30):
    c.execute("INSERT INTO customers VALUES (?,?,?,?)",
              (i, f"Customer {i}", "US", "low"))


def add_transaction(customer, amount, country, num_days_ago):
    time_stamp = (now - timedelta(days=num_days_ago, hours=random.randint(0, 23))).isoformat()
    c.execute("INSERT INTO transactions (customer_id, amount, country, timestamp) VALUES (?,?,?,?)",
                  (customer, round(amount, 2), country, time_stamp))

for _ in range(200):
    add_transaction(random.randint(1, 30), random.uniform(20, 2000), "US", random.randint(0, 30))

#Planted patterns -> for evaluation

for d in range(5):
    add_transaction(7, random.uniform(9500, 9900), "US", d)
add_transaction(12, 85000, "US", 1) #sudden huge transfer
for d in range(4):
    add_transaction(20, random.uniform(500, 3000), "KP", d)

conn.commit()
print("Done:", c.execute("SELECT COUNT(*) FROM transactions").fetchone()[0], "transactions")