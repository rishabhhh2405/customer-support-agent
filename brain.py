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
VECTORIZER = TfidfVectorizer(lowercase=True, ngram_range=(1, 2))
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