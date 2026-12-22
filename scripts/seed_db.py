import sqlite3


def seed(db_path: str = "supportops.db") -> None:
    connection = sqlite3.connect(db_path)
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL,
            total REAL NOT NULL, delivered INTEGER NOT NULL DEFAULT 0,
            refunded_amount REAL NOT NULL DEFAULT 0
        );
        """)
    customers = [(f"cust-{number:03}", f"Demo Customer {number}") for number in range(1, 6)]
    connection.executemany("INSERT OR IGNORE INTO customers(id, name) VALUES (?, ?)", customers)
    statuses = ("processing", "shipped", "delivered", "cancelled")
    orders = [
        (
            f"ORD-{1000 + number}",
            f"cust-{((number - 1) % 5) + 1:03}",
            statuses[(number - 1) % len(statuses)],
            299 + number * 137,
            1 if number % 3 == 0 else 0,
            0,
        )
        for number in range(1, 21)
    ]
    connection.executemany(
        """
        INSERT OR IGNORE INTO orders
        (id, customer_id, status, total, delivered, refunded_amount)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        orders,
    )
    connection.commit()
    connection.close()


if __name__ == "__main__":
    seed()
