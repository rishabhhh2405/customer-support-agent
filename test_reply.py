from brain import get_reply

TEST_MESSAGES = [
    "hello",
    "how long will the refund take",
    "where is my order ORD1003",
    "track ord1002 please",
    "order ORD9999",
    "my product is damaged",
    "I want to talk to a human",
    "this is the worst service ever",
    "ORD1002 is late and I am so frustrated with this terrible delivery",
    "okay",
    "tell me a joke",
]

for msg in TEST_MESSAGES:
    r = get_reply(msg)
    print("=" * 70)
    print("You:", msg)
    print(f"[action: {r['action']} | intent: {r['intent']} | ticket: {r['ticket_id']}]")
    print("Bot:", r["reply"])

print("=" * 70)
print("Now try your own messages. Type 'quit' to stop.")
while True:
    msg = input("You: ").strip()
    if msg.lower() == "quit":
        break
    r = get_reply(msg)
    print(f"[action: {r['action']} | intent: {r['intent']} | ticket: {r['ticket_id']}]")
    print("Bot:", r["reply"])