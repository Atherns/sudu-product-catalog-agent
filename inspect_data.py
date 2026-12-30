
import json
from pathlib import Path

# Load product dataset
with open("data/products.json", "r", encoding="utf-8") as f:
    products = json.load(f)

# Load evaluation queries
with open("eval/queries.json", "r", encoding="utf-8") as f:
    queries = json.load(f)

print("=" * 50)
print("PRODUCT DATA INSPECTION")
print("=" * 50)

print("\nTotal products:", len(products))

print("\nFirst product:")
print(json.dumps(products[0], indent=2))

print("\nProduct fields:")
print(list(products[0].keys()))

print("\n" + "=" * 50)
print("EVALUATION DATA INSPECTION")
print("=" * 50)

print("\nTotal evaluation queries:", len(queries))

print("\nFirst evaluation query:")
print(json.dumps(queries[0], indent=2))

print("\nAll evaluation queries:")
for i, item in enumerate(queries, 1):
    print(f"{i}. {item}")

print("\n" + "=" * 50)
print("INSPECTION COMPLETED")
print("=" * 50)
