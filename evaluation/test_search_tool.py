from tools.product_tools import (
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
)

print("Available tools:")

for tool in [
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
]:
    print(f"- {tool.name}")

print("\nView shortlist schema:")
print(view_shortlist.args)

print("\nAll four tools imported successfully!")