from brain import find_best_faq, THRESHOLD

TEST_MESSAGES = [
    "hello",
    "how long will the refund take",
    "i want to send back my shoes",
    "is cod available",
    "where is my package",
    "my phone arrived broken",
    "can I use upi",
    "what time are you open",
    "tell me a joke",
    "asdfgh",
]

print("Threshold:", THRESHOLD)
print("-" * 60)
for msg in TEST_MESSAGES:
    faq, score = find_best_faq(msg)
    verdict = "ANSWER" if score >= THRESHOLD else "ESCALATE"
    print(f"{msg!r:40} -> {faq['id']:18} {score:.2f}  {verdict}")

print("-" * 60)
print("Now try your own messages. Type 'quit' to stop.")
while True:
    msg = input("You: ").strip()
    if msg.lower() == "quit":
        break
    faq, score = find_best_faq(msg)
    verdict = "ANSWER" if score >= THRESHOLD else "ESCALATE"
    print(f"   match: {faq['id']} | score: {score:.2f} | {verdict}")
    if score >= THRESHOLD:
        print("Bot:", faq["answer"])