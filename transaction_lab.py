
import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE accounts (
        account_id INTEGER PRIMARY KEY,
        balance INTEGER NOT NULL
    )
""")

cursor.execute(
    "INSERT INTO accounts VALUES (1, 1000)"
)

cursor.execute(
    "INSERT INTO accounts VALUES (2, 200)"
)

connection.commit()

try:
    cursor.execute("BEGIN")

    cursor.execute("""
        UPDATE accounts
        SET balance = balance - 500
        WHERE account_id = 1
    """)

    # Simulate an unexpected failure
    raise RuntimeError("Transfer failed!")

    cursor.execute("""
        UPDATE accounts
        SET balance = balance + 500
        WHERE account_id = 2
    """)

    connection.commit()

except Exception as error:
    print("Error:", error)
    connection.rollback()

cursor.execute("SELECT * FROM accounts")
print("Balances:", cursor.fetchall())

connection.close()
