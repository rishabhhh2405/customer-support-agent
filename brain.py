import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).parent
FAQ_PATH = BASE_DIR / "data" / "faq.json"

# If the best match scores below this, we don't trust it.
THRESHOLD = 0.3


def load_faq():
    with open(FAQ_PATH, encoding="utf-8") as f:
        return json.load(f)


FAQ = load_faq()

# Step 1: flatten every example question into one list.
# TRAIN_IDX remembers which FAQ entry each question belongs to.
TRAIN_TEXTS = []
TRAIN_IDX = []
for i, item in enumerate(FAQ):
    for question in item["questions"]:
        TRAIN_TEXTS.append(question)
        TRAIN_IDX.append(i)

# Step 2: turn all those questions into TF-IDF numbers (done once).
VECTORIZER = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), stop_words="english")
MATRIX = VECTORIZER.fit_transform(TRAIN_TEXTS)


def find_best_faq(message):
    """Return (best_faq_entry, score) for a customer message."""
    message_vector = VECTORIZER.transform([message])
    scores = cosine_similarity(message_vector, MATRIX)[0]
    best = scores.argmax()
    return FAQ[TRAIN_IDX[best]], float(scores[best])

# ---------- Day 4: order ID detection ----------
import re

ORDER_ID_PATTERN = re.compile(r"\bORD\d{3,6}\b", re.IGNORECASE)


def extract_order_id(message):
    """Find an order ID like ORD1003 in a message. Returns it in capitals, or None."""
    match = ORDER_ID_PATTERN.search(message)
    return match.group(0).upper() if match else None

# ---------- Day 5: sentiment, escalation and get_reply ----------
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from database import init_db, get_order, create_ticket

init_db()  # make sure the tables exist

ANALYZER = SentimentIntensityAnalyzer()

# VADER gives a score from -1 (very negative) to +1 (very positive).
ANGRY_SCORE = -0.5
VERY_ANGRY_SCORE = -0.7

HUMAN_PHRASES = [
    "human", "real person", "live agent", "agent", "representative",
    "talk to someone", "speak to someone", "talk to a person",
    "speak to a person", "manager", "supervisor",
]
COMPLAINT_WORDS = [
    "complaint", "complain", "worst", "scam", "fraud", "cheat",
    "useless", "pathetic", "terrible", "legal action", "consumer court",
]

HUMAN_PATTERN = re.compile(r"\b(?:" + "|".join(HUMAN_PHRASES) + r")", re.IGNORECASE)
COMPLAINT_PATTERN = re.compile(r"\b(?:" + "|".join(COMPLAINT_WORDS) + r")", re.IGNORECASE)

STATUS_NOTES = {
    "Processing": "We're preparing your order and it will ship soon.",
    "Shipped": "It's on its way to you.",
    "Out for Delivery": "It should reach you today.",
    "Delivered": "If you haven't received it, please let us know.",
    "Cancelled": "Any payment made is refunded within 5-7 business days.",
}


def get_sentiment(message):
    return ANALYZER.polarity_scores(message)["compound"]


def format_order_reply(order):
    text = f"Order {order['order_id']} ({order['item']}) is {order['status']}."
    if order["expected_delivery"]:
        label = "Delivery date" if order["status"] == "Delivered" else "Expected delivery"
        text += f" {label}: {order['expected_delivery']}."
    note = STATUS_NOTES.get(order["status"])
    if note:
        text += " " + note
    return text


def get_reply(message):
    """
    Decide what to do with a customer message.
    Returns a dict: reply, action, ticket_id, intent, score
    """
    message = message.strip()
    result = {"reply": "", "action": "", "ticket_id": None, "intent": None, "score": None}

    if not message:
        result["reply"] = "Please type your question and I'll do my best to help."
        result["action"] = "empty"
        return result

    sentiment = get_sentiment(message)
    wants_human = bool(HUMAN_PATTERN.search(message))
    has_complaint = bool(COMPLAINT_PATTERN.search(message))
    is_angry = sentiment <= ANGRY_SCORE

    # Step 1: order lookup
    order_text = None
    order_id = extract_order_id(message)
    if order_id:
        order = get_order(order_id)
        if order:
            order_text = format_order_reply(order)
            result["intent"] = "order_status"
        else:
            order_text = (f"I couldn't find an order with ID {order_id}. "
                          "Please check the ID and try again.")

    # Step 2: upset customer or wants a human -> ticket
    if wants_human or has_complaint or is_angry:
        very_upset = has_complaint or sentiment <= VERY_ANGRY_SCORE
        priority = "high" if very_upset else "normal"
        reason = "customer asked for a human" if wants_human else "unhappy customer"
        ticket_id = create_ticket(message, reason, priority)
        escalation = (f"I'm sorry for the trouble. I've passed this to our support team "
                      f"as ticket #{ticket_id}, and a human agent will contact you within "
                      f"24 hours. You can also email support@shopeasy.example.")
        result["reply"] = (order_text + "\n\n" + escalation) if order_text else escalation
        result["action"] = "escalated"
        result["ticket_id"] = ticket_id
        return result

    # Step 3: order status reply
    if order_text:
        result["reply"] = order_text
        result["action"] = "order_status"
        return result

    # Step 4: FAQ match
    faq, score = find_best_faq(message)
    result["score"] = score
    if score >= THRESHOLD:
        result["reply"] = faq["answer"]
        result["action"] = "faq"
        result["intent"] = faq["id"]
        return result

    # Step 5: fallback
    if len(message.split()) <= 3:
        result["reply"] = ("Could you tell me a bit more? I can help with orders, "
                           "returns, refunds, shipping, payments and your account.")
        result["action"] = "clarify"
        return result

    ticket_id = create_ticket(message, "bot could not find an answer", "normal")
    result["reply"] = (f"I'm not sure about that one, so I've passed it to our team as "
                       f"ticket #{ticket_id}. A human agent will get back to you within "
                       f"24 hours.")
    result["action"] = "escalated"
    result["ticket_id"] = ticket_id
    return result