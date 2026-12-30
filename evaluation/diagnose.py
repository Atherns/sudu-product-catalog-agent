
from catalog.service import CatalogService
from services.hybrid_search import HybridSearch

catalog = CatalogService()
engine = HybridSearch(catalog=catalog)

failed_queries = [
    ("armoured cable 6mm", "P-0022"),
    ("TORQMAX", "P-0043"),
    ("wd40", "P-0055"),
    ("elcb", "P-0026"),
    ("hard hat with vents", "P-0049"),
    ("rust loosener can", "P-0055"),
    ("disposable hand protection", "P-0050"),
    ("fluorescent worker jacket", "P-0052"),
    ("spike arrestor for switchboard", "P-0029"),
    ("dynabolt", "P-0007"),
]

for query, expected_id in failed_queries:

    print("\n" + "=" * 65)
    print("QUERY:", query)

    expected = catalog.get_product(expected_id)

    print("\nEXPECTED PRODUCT:")
    print("ID:", expected["id"])
    print("Name:", expected["name"])
    print("Code:", expected["code"])
    print("Description:", expected["description"])

    result = engine.search(query, top_k=5)

    print("\nTOP 5 SEARCH RESULTS:")

    for i, item in enumerate(result["results"], 1):

        product = item["product"]

        print(
            f"{i}. {product['id']} | "
            f"{product['name']} | "
            f"Score: {item['score']} | "
            f"TF-IDF: {item['semantic_score']} | "
            f"Keyword: {item['keyword_score']} | "
            f"Exact Code: {item['exact_code']} | "
            f"Exact Name: {item['exact_name']} | "
            f"Measurement: {item['measurement_match']}"
        )

    print("\nSearch status:", result["status"])
