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

# ---------- Day 7: admin dashboard helpers ----------
def get_tickets(status=None):
    """Return tickets (newest first). Pass status='open' or 'resolved' to filter."""
    conn = get_connection()
    if status:
        rows = conn.execute(
            "SELECT * FROM tickets WHERE status = ? ORDER BY id DESC", (status,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_ticket_status(ticket_id, status):
    """Change a ticket's status, e.g. 'open' or 'resolved'."""
    conn = get_connection()
    conn.execute("UPDATE tickets SET status = ? WHERE id = ?", (status, ticket_id))
    conn.commit()
    conn.close()


def get_unanswered():
    """Customer messages the bot could not answer (tickets created by the fallback)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, customer_message, created_at FROM tickets "
        "WHERE reason = 'bot could not find an answer' ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_stats():
    """Numbers for the top of the dashboard."""
    conn = get_connection()
    stats = {
        "sessions": conn.execute("SELECT COUNT(DISTINCT session_id) FROM chats").fetchone()[0],
        "user_messages": conn.execute("SELECT COUNT(*) FROM chats WHERE role = 'user'").fetchone()[0],
        "total_tickets": conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0],
        "open_tickets": conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'open'").fetchone()[0],
        "high_open": conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE status = 'open' AND priority = 'high'"
        ).fetchone()[0],
    }
    conn.close()
    return stats


def get_sessions():
    """List of conversations, newest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT session_id, MIN(created_at) AS started, COUNT(*) AS messages "
        "FROM chats GROUP BY session_id ORDER BY started DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_chat_history(session_id):
    """All messages of one conversation, oldest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT role, message, created_at FROM chats WHERE session_id = ? ORDER BY id",
        (session_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]

# ---------- Day 7: admin dashboard helpers ----------
def get_tickets(status=None):
    """Return tickets (newest first). Pass status='open' or 'resolved' to filter."""
    conn = get_connection()
    if status:
        rows = conn.execute(
            "SELECT * FROM tickets WHERE status = ? ORDER BY id DESC", (status,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_ticket_status(ticket_id, status):
    """Change a ticket's status, e.g. 'open' or 'resolved'."""
    conn = get_connection()
    conn.execute("UPDATE tickets SET status = ? WHERE id = ?", (status, ticket_id))
    conn.commit()
    conn.close()


def get_unanswered():
    """Customer messages the bot could not answer (tickets created by the fallback)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, customer_message, created_at FROM tickets "
        "WHERE reason = 'bot could not find an answer' ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_stats():
    """Numbers for the top of the dashboard."""
    conn = get_connection()
    stats = {
        "sessions": conn.execute("SELECT COUNT(DISTINCT session_id) FROM chats").fetchone()[0],
        "user_messages": conn.execute("SELECT COUNT(*) FROM chats WHERE role = 'user'").fetchone()[0],
        "total_tickets": conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0],
        "open_tickets": conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'open'").fetchone()[0],
        "high_open": conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE status = 'open' AND priority = 'high'"
        ).fetchone()[0],
    }
    conn.close()
    return stats


def get_sessions():
    """List of conversations, newest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT session_id, MIN(created_at) AS started, COUNT(*) AS messages "
        "FROM chats GROUP BY session_id ORDER BY started DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_chat_history(session_id):
    """All messages of one conversation, oldest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT role, message, created_at FROM chats WHERE session_id = ? ORDER BY id",
        (session_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]