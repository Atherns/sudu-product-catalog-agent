
from catalog.service import CatalogService

catalog = CatalogService()

product_ids = [
    "P-0007",
    "P-0013",
    "P-0022",
    "P-0029",
    "P-0042",
    "P-0043",
    "P-0048",
    "P-0049",
    "P-0050",
    "P-0052",
    "P-0055",
]

for product_id in product_ids:
    product = catalog.get_product(product_id)

    print("\n" + "=" * 60)
    print("ID:", product["id"])
    print("Name:", product["name"])
    print("Code:", product["code"])
    print("Category:", product["category"])
    print("Description:", product["description"])
