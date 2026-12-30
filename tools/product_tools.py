import asyncio

from typing import Annotated, Any

from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langgraph.prebuilt import InjectedState
from langchain_core.tools import InjectedToolCallId
from langgraph.types import Command

from catalog.service import CatalogService
from services.hybrid_search import HybridSearch


# Initialise catalogue and search services.
catalog = CatalogService()
search_engine = HybridSearch(catalog=catalog)



def limit_tool_output(data: dict[str, Any], max_chars: int = 1900) -> dict[str, Any]:
    """
    Keep dictionary tool responses within the character limit.
    Remove items progressively if the response is too large.
    """
    import json

    def measure(response):
        return len(json.dumps(response, ensure_ascii=False, default=str))

    if measure(data) <= max_chars:
        return data

    compact = {
        "status": data.get("status", "success"),
        "message": "Output shortened to fit the tool response limit.",
        "truncated": True,
    }

    # Preserve summary information where available.
    for key in ("total_products", "total_quantity"):
        if key in data:
            compact[key] = data[key]

    # Retain as many items or choices as will fit.
    list_key = "items" if "items" in data else (
        "choices" if "choices" in data else None
    )

    if list_key:
        compact[list_key] = []

        for item in data[list_key]:
            compact[list_key].append(item)

            if measure(compact) > max_chars:
                compact[list_key].pop()
                break

    # Ensure the fallback itself fits.
    while measure(compact) > max_chars and list_key and compact[list_key]:
        compact[list_key].pop()

    return compact

@tool
def search_products(
    query: str,
    category: str | None = None,
    top_k: int = 5,
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command | dict[str, Any]:
    """
    Search the product catalogue by product name, code,
    description, technical specifications, or alternative names.

    Automatically select a product only when the search
    confidence requirements are satisfied. Otherwise,
    return matching choices for user clarification.
    """

    if not query or not query.strip():
        return limit_tool_output({
            "status": "error",
            "message": "Please enter a product name or code."
        })

    top_k = max(1, min(top_k, 5))

    try:
        result = search_engine.search(
            query=query.strip(),
            category=category,
            top_k=top_k,
        )

        results = result.get("results", [])
        status = result.get("status")

        if not results:
            return limit_tool_output({
                "status": "no_results",
                "message": (
                    "No matching products were found. "
                    "Try another product name or code."
                ),
            })

        if status != "selected":
            choices = []

            for item in results[:5]:
                product = item["product"]

                choices.append({
                    "product_id": product["id"],
                    "name": product["name"],
                    "code": product["code"],
                    "category": product["category"],
                })

            return limit_tool_output({
                "status": "needs_clarification",
                "message": (
                    "I found several possible matches. "
                    "Please choose one of these products."
                ),
                "choices": choices,
            })

        selected = result.get("selected_product")

        if not selected:
            return limit_tool_output({
                "status": "needs_clarification",
                "message": "Please confirm the matching product.",
                "choices": [],
            })

        return Command(
            update={
                "selected_product": selected,
                "messages": [
                    ToolMessage(
                        content=(
                            f"Selected product: {selected['name']} "
                            f"({selected['id']})."
                        ),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    except Exception:
        return limit_tool_output({
            "status": "error",
            "message": "Product search encountered an error. Please try again."
        })

@tool
async def get_product_details(
    product_id: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    """
    Retrieve complete information about a product using its product ID.

    Use this tool after the user confirms or selects a product
    from the search results.
    """
    try:
        product = await asyncio.to_thread(
            catalog.get_product,
            product_id.strip()
        )

        return Command(
            update={
                "selected_product": product,
                "messages": [
                    ToolMessage(
                        content=(
                            f"Product selected successfully: "
                            f"{product['name']} ({product['id']})."
                        ),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    except Exception:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content=(
                            f"Product ID '{product_id}' was not found. "
                            "Please check the product ID and try again."
                        ),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

@tool
def add_to_shortlist(
    product_id: str,
    quantity: int = 1,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command | dict[str, Any]:
    """
    Add a verified catalogue product to the shortlist.

    The product ID must exist in the catalogue.
    Quantity must be a positive integer.
    """
    try:
        if quantity <= 0:
            return limit_tool_output({
                "status": "error",
                "message": "Quantity must be greater than zero."
            })

        # Verify that the product exists.
        product = catalog.get_product(product_id.strip())

        shortlist_item = {
            "product_id": product["id"],
            "name": product["name"],
            "code": product["code"],
            "quantity": quantity,
        }

        return Command(
            update={
                "shortlist": shortlist_item,
                "messages": [
                    ToolMessage(
                        content=(
                            f"Added {quantity} unit(s) of "
                            f"{product['name']} to the shortlist."
                        ),
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    except Exception:
        return limit_tool_output({
            "status": "error",
            "message": (
                f"Product '{product_id}' could not be found. "
                "Please search for a valid product first."
            )
        })

@tool
def view_shortlist(
    state: Annotated[dict, InjectedState],
) -> dict[str, Any]:
    """
    View all products currently stored in the user's shortlist,
    including their quantities.
    """
    shortlist = state.get("shortlist", [])

    if not shortlist:
        return limit_tool_output({
            "status": "empty",
            "message": "Your shortlist is currently empty."
        })

    items = []
    total_quantity = 0

    for item in shortlist:
        quantity = item.get("quantity", 0)
        total_quantity += quantity

        items.append({
            "product_id": item.get("product_id"),
            "name": item.get("name"),
            "code": item.get("code"),
            "quantity": quantity,
        })

    return limit_tool_output({
        "status": "success",
        "items": items,
        "total_products": len(items),
        "total_quantity": total_quantity,
    })