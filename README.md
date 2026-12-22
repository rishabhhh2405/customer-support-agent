# 🛒 ShopEasy AI Customer Support Agent

A customer support chatbot that answers FAQs, tracks orders, detects unhappy customers and escalates to a human with a support ticket. It comes with a password-protected admin dashboard.

**Built with zero paid AI services.** Instead of a paid LLM API it uses classic NLP (TF-IDF and VADER sentiment), so it runs for free and every decision is explainable.

**🔴 Live demo:** https://shopeasy-support.streamlit.app/

## Screenshots

| Customer chat | Admin dashboard |
|---|---|
| ![Chat](screenshots/chat.png) | ![Admin](screenshots/admin.png) |

## Features

- **FAQ answering:** TF-IDF and cosine similarity match the customer's question to the closest FAQ, with stop-word filtering and a confidence threshold
- **Order tracking:** detects order IDs (like `ORD1003`) in a message and reads the status from SQLite
- **Smart escalation:** VADER sentiment plus complaint and "talk to a human" detection create a support ticket automatically (high priority for very upset customers)
- **Conversation memory:** each chat has a session, and every message is logged
- **Admin dashboard:** stats, ticket management (resolve and reopen), conversation viewer
- **Feedback loop:** an "Unanswered questions" list shows what the bot failed on, so new phrasings can be added to the FAQ

## How the bot decides

1. Is there an order ID in the message? Look it up in the database.
2. Is the customer upset, or asking for a human? Create a ticket and tell them a person will follow up.
3. Order ID only? Reply with the order status.
4. Closest FAQ above the confidence threshold? Send that answer.
5. Otherwise: ask for clarification (very short messages) or create a ticket.

## Tech stack

Python · Streamlit · SQLite · scikit-learn (TF-IDF) · vaderSentiment · Streamlit Community Cloud

## Project structure

```
customer-support-agent/
├── app.py            # customer chat screen
├── brain.py          # matching, sentiment, escalation logic (get_reply)
├── database.py       # SQLite tables and helper functions
├── pages/
│   └── admin.py      # password-protected admin dashboard
├── data/
│   └── faq.json      # knowledge base
├── test_brain.py     # test the FAQ matcher
├── test_db.py        # test database and order lookup
├── test_reply.py     # test the full decision flow
└── requirements.txt
```

## Run it locally

```
git clone https://github.com/rishabhhh2405/customer-support-agent.git
cd customer-support-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` with the admin password:

```
ADMIN_PASSWORD = "choose-a-password"
```

Then start the app:

```
streamlit run app.py
```

Try the sample orders `ORD1001` to `ORD1008`.

## Design decisions and limitations

- **Rule-based, not an LLM:** it only understands wording close to what is in the FAQ. The unanswered-questions list is how new phrasings get added, and matching accuracy improved a lot just by adding variations and removing filler words.
- **Why no paid AI:** it keeps the project free, fast and fully explainable.
- **Demo data:** a fictional store with fake orders. The SQLite database is recreated automatically, and on the free cloud host its data resets when the app restarts.

## What I learned

TF-IDF and cosine similarity, sentiment analysis, rule-based decision flows, human-in-the-loop escalation, SQLite and SQL aggregation, session state in Streamlit, testing and tuning with sample messages, secrets management and deployment.

## Future improvements

- Optional free-tier LLM layer to rephrase answers, with the rule-based answer as fallback
- Telegram channel using the same `get_reply()` function
- Hindi and Marathi support
- Embeddings-based retrieval for larger knowledge bases

Built by [Rishabh](https://github.com/rishabhhh2405)