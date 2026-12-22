import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL,
    total REAL NOT NULL, delivered INTEGER NOT NULL DEFAULT 0,
    refunded_amount REAL NOT NULL DEFAULT 0,
    FOREIGN KEY(customer_id) REFERENCES customers(id)
);
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT, issue TEXT NOT NULL,
    priority TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS refunds (
    id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL,
    amount REAL NOT NULL, reason TEXT NOT NULL, status TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS approvals (
    id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL,
    amount REAL NOT NULL, reason TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS handoffs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, reason TEXT NOT NULL,
    summary TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(db_path: str = "supportops.db") -> sqlite3.Connection:
    connection = sqlite3.connect(db_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def initialize(db_path: str = "supportops.db") -> sqlite3.Connection:
    connection = connect(db_path)
    connection.executescript(SCHEMA)
    connection.commit()
    return connection


def get_order(connection: sqlite3.Connection, order_id: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def is_owned_by(connection: sqlite3.Connection, order_id: str, customer_id: str) -> bool:
    row = connection.execute(
        "SELECT 1 FROM orders WHERE id = ? AND customer_id = ?", (order_id, customer_id)
    ).fetchone()
    return row is not None
