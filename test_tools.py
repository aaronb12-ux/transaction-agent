from tools import *

print(run_sql_query("SELECT customer_id, amount FROM transactions WHERE amount > 9000"))
print(run_sql_query("DROP TABLE customers"))                      # should be rejected
print(run_sql_query("SELECT 1; DELETE FROM customers"))          # should be rejected
print(run_sql_query("SELECT * FROM nonexistent"))                # should return an error, not crash
print(get_customer_profile(7))
print(get_customer_profile(999))
print(flag_for_review(7, "test"))