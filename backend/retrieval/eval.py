import json
from collections import Counter

titles = Counter()

with open("datasets/processed/corpus.jsonl", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        titles[item["title"]] += 1

print("Unique articles:", len(titles))

print("\nFirst 50 article titles:\n")

for title in list(titles.keys())[:50]:
    print(title)