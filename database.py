import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "support.db"

# (order_id, customer_name, item, status, expected_delivery)
SAMPLE_ORDERS = [
    ("ORD1001", "Aarav Sharma", "Wireless Earbuds", "Delivered", "2026-12-10"),
    ("ORD1002", "Priya Patil", "Running Shoes", "Shipped", "2026-12-22"),
    ("ORD1003", "Rohan Mehta", "Cotton T-Shirt (Pack of 3)", "Out for Delivery", "2026-12-20"),
    ("ORD1004", "Sneha Kulkarni", "Backpack", "Processing", "2026-12-26"),
    ("ORD1005", "Vikram Singh", "Smart Watch", "Cancelled", None),
    ("ORD1006", "Ananya Desai", "Water Bottle", "Delivered", "2026-12-15"),
    ("ORD1007", "Karan Joshi", "Bluetooth Speaker", "Shipped", "2026-12-23"),
    ("ORD1008", "Neha Iyer", "Desk Lamp", "Processing", "2026-12-27"),
]


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def init_db():
    """Create tables if they do not exist, and add sample orders once."""
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            item TEXT NOT NULL,
            status TEXT NOT NULL,
            expected_delivery TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_message TEXT NOT NULL,
            reason TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'normal',
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    if count == 0:
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", SAMPLE_ORDERS)

    conn.commit()
    conn.close()


def get_order(order_id):
    """Return the order as a dict, or None if not found."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM orders WHERE order_id = ?", (order_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def create_ticket(message, reason, priority="normal"):
    """Save a support ticket and return its id."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO tickets (customer_message, reason, priority, status, created_at) "
        "VALUES (?, ?, ?, 'open', ?)",
        (message, reason, priority, now()),
    )
    conn.commit()
    ticket_id = cur.lastrowid
    conn.close()
    return ticket_id


def save_chat(session_id, role, message):
    """Save one chat message. role is 'user' or 'bot'."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO chats (session_id, role, message, created_at) VALUES (?, ?, ?, ?)",
        (session_id, role, message, now()),
    )
    conn.commit()
    conn.close()