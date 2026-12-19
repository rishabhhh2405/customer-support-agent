import json

with open("data/faq.json", encoding="utf-8") as f:
    faq = json.load(f)

print(len(faq), "FAQ entries loaded")
for item in faq:
    print("-", item["id"], "|", len(item["questions"]), "questions")