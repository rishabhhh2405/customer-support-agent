from database import init_db, get_order, create_ticket, save_chat
from brain import extract_order_id

init_db()

messages = [
    "where is my order ORD1003",
    "track ord1002 please",
    "status of ORD1005",
    "order ORD9999",
    "no order id here",
]

for msg in messages:
    order_id = extract_order_id(msg)
    if order_id is None:
        print(f"{msg!r:30} -> no order ID found")
        continue
    order = get_order(order_id)
    if order:
        print(f"{msg!r:30} -> {order['item']} | {order['status']} | delivery: {order['expected_delivery']}")
    else:
        print(f"{msg!r:30} -> {order_id} not found in database")

ticket_id = create_ticket("Test message", "test", "low")
print("Created test ticket #", ticket_id)
save_chat("test-session", "user", "hello")
print("Saved a test chat row")