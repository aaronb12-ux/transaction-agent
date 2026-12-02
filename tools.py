import sqlite3, json
from datetime import datetime

DB_PATH = "bank.db"
MAX_ROWS = 50

def run_sql_query(query: str):
    q = query.strip().rstrip(";") #returns original query

    #first guard -> must be a single SELECT statement
    if not q.lower().startswith("select"):
        return {"error": "Only SELECT queries are allowed."}
    if ";" in q:
        return {"error": "Multiple statements are not allowed."}

    #second guard -> the database connection itself is read only

    try: #connect to db and execute command (read!)
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(q).fetchmany(MAX_ROWS)
        return {"rows": [dict(r) for r in rows], "truncated_at": MAX_ROWS}
     
    except Exception as e: #above command fails -> we couldnt read, so exepction
        return {"error": str(e)}

def get_customer_profile(customer_id: int):

    if not isinstance(customer_id, int):
        return {"error": "customer_id must be an integer."}
    
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) #connect to DB and select target customer
    conn.row_factory = sqlite3.Row
    cust = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if not cust:
        conn.close()
        return {"error": f"No customer with id {customer_id}."}
    stats = conn.execute( #gather from transactions table: amount of transactions, total amount, and max transaction
        "SELECT COUNT(*) AS transaction_count, SUM(amount) AS total, MAX(amount) AS largest "
        "FROM transactions WHERE customer_id = ?", (customer_id,)).fetchone()
    conn.close()
    return {"customer": dict(cust), "stats": dict(stats)}

def flag_for_review(customer_id: int, reason: str):
    entry = {"time": datetime.now().isoformat(), "customer_id": customer_id}

    with open("floags.log", "a") as f:
        f.write(json.dumps(entry) + "\n")
    return {"status": "flagged", "customer_id": customer_id}