
from agent.state import merge_shortlist


# Test 1: Add a product.
shortlist = merge_shortlist(
    [],
    [{"product_id": "P-0001", "quantity": 5}]
)

print("Test 1:", shortlist)


# Test 2: Add the same product again.
shortlist = merge_shortlist(
    shortlist,
    [{"product_id": "P-0001", "quantity": 3}]
)

print("Test 2:", shortlist)


# Test 3: Add another product.
shortlist = merge_shortlist(
    shortlist,
    [{"product_id": "P-0002", "quantity": 2}]
)

print("Test 3:", shortlist)


# Test 4: Replace and clear the shortlist.
shortlist = merge_shortlist(
    shortlist,
    {"operation": "replace", "items": []}
)

print("Test 4:", shortlist)
