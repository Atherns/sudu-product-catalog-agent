
from catalog.service import CatalogService, ProductNotFound

# Initialize catalog
catalog = CatalogService()

print("=" * 50)
print("CATALOG BACKEND VERIFICATION")
print("=" * 50)

# Test 1: All products
products = catalog.all_products()
print(f"\n1. Total products: {len(products)}")

# Test 2: Categories
categories = catalog.list_categories()
print(f"\n2. Total categories: {len(categories)}")
print("Categories:", categories)

# Test 3: Keyword search
results = catalog.search("laptop", limit=5)
print(f"\n3. Search results: {len(results)}")

for product in results:
    print(product["id"], "-", product["name"])

# Test 4: Category filtering
if categories:
    category = categories[0]
    results = catalog.search(
        "laptop",
        category=category,
        limit=10
    )

    wrong_category = [
        p for p in results
        if p["category"] != category
    ]

    print(f"\n4. Category filtering: {category}")
    print("Returned products:", len(results))
    print("Incorrect category products:", len(wrong_category))

# Test 5: Product lookup
if products:
    product_id = products[0]["id"]
    product = catalog.get_product(product_id)

    print("\n5. Product lookup:", product["name"])

# Test 6: Invalid product ID
try:
    catalog.get_product("INVALID_PRODUCT_ID")
except ProductNotFound:
    print("\n6. Invalid product ID: Handled correctly")

# Test 7: Pagination
page_1 = catalog.search("laptop", limit=2, offset=0)
page_2 = catalog.search("laptop", limit=2, offset=2)

print("\n7. Pagination")
print("Page 1:", [p["id"] for p in page_1])
print("Page 2:", [p["id"] for p in page_2])

# Test 8: Async search
import asyncio

async def test_async():
    async_results = await catalog.search_async(
        "laptop",
        limit=5
    )

    sync_results = catalog.search(
        "laptop",
        limit=5
    )

    print("\n8. Async search")
    print("Same results:", async_results == sync_results)

asyncio.run(test_async())

print("\n" + "=" * 50)
print("VERIFICATION COMPLETED")
print("=" * 50)

print("\n9. CATEGORY FILTER VERIFICATION")

products = catalog.all_products()

# Select a real product
sample = products[0]

query = sample["name"]
correct_category = sample["category"]

# Pick a different category
other_category = next(
    c for c in catalog.list_categories()
    if c != correct_category
)

print("Search query:", query)
print("Actual category:", correct_category)
print("Requested category:", other_category)

results = catalog.search(
    query,
    category=other_category,
    limit=10
)

print("Results returned:", len(results))

for product in results:
    print(product["name"], "-", product["category"])

if any(p["category"] != other_category for p in results):
    print("BUG CONFIRMED: Category filter is not applied!")
else:
    print("Category filter passed this test.")
