import json
import random
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]

INPUT = BASE / "datasets" / "qa" / "squad_dataset.json"

OUTPUT = BASE / "datasets" / "qa"

random.seed(42)

with open(INPUT, encoding="utf-8") as f:
    data = json.load(f)

random.shuffle(data)

n = len(data)

train = data[: int(0.8 * n)]
val = data[int(0.8 * n): int(0.9 * n)]
test = data[int(0.9 * n):]

for name, dataset in [
    ("train.json", train),
    ("validation.json", val),
    ("test.json", test),
]:
    with open(OUTPUT / name, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

print(f"Total: {n}")
print(f"Train: {len(train)}")
print(f"Validation: {len(val)}")
print(f"Test: {len(test)}")