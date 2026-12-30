
from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


def merge_shortlist(current: list | None, update: Any) -> list:
    """
    Merge shortlist updates.

    - New products are appended.
    - Existing product quantities are added together.
    - A replace operation clears the existing shortlist.
    """

    current = list(current or [])

    # Handle an explicit replacement operation.
    if isinstance(update, dict) and update.get("operation") == "replace":
        return list(update.get("items", []))

    # Accept either one item or a list of items.
    if isinstance(update, dict):
        incoming_items = [update]
    elif isinstance(update, list):
        incoming_items = update
    else:
        raise TypeError("Shortlist update must be a dictionary or list.")

    merged = [dict(item) for item in current]

    for new_item in incoming_items:
        new_item = dict(new_item)
        product_id = new_item.get("product_id")

        if not product_id:
            raise ValueError("Every shortlist item needs a product_id.")

        quantity = int(new_item.get("quantity", 1))

        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        existing = next(
            (
                item for item in merged
                if item.get("product_id") == product_id
            ),
            None
        )

        if existing:
            existing["quantity"] = (
                int(existing.get("quantity", 0)) + quantity
            )
        else:
            new_item["quantity"] = quantity
            merged.append(new_item)

    return merged


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    selected_product: dict | None
    shortlist: Annotated[list[dict], merge_shortlist]
