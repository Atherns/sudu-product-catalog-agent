
import logging

from langchain_core.messages import AIMessage

from agent.graph import build_agent
from evaluation.fake_model import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


model = ToolCallingFakeModel(
    responses=[
        # First request: add 5 units
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "add_to_shortlist",
                    "args": {
                        "product_id": "P-0001",
                        "quantity": 5,
                    },
                    "id": "call_add_001",
                    "type": "tool_call",
                }
            ],
        ),
        AIMessage(content="Added 5 units."),

        # Second request: add another 3 units
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "add_to_shortlist",
                    "args": {
                        "product_id": "P-0001",
                        "quantity": 3,
                    },
                    "id": "call_add_002",
                    "type": "tool_call",
                }
            ],
        ),
        AIMessage(content="Added another 3 units."),
    ]
)


agent = build_agent(model)

config = {
    "configurable": {
        "thread_id": "shortlist-demo-001"
    }
}


# First conversation turn
print("\n========== TURN 1 ==========")

result1 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Add 5 units of P-0001 to my shortlist."
            }
        ],
        "selected_product": None,
        "shortlist": [],
    },
    config=config,
)

print("Shortlist after Turn 1:")
print(result1["shortlist"])


# Second conversation turn using the SAME thread_id
print("\n========== TURN 2 ==========")

result2 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Add another 3 units of P-0001."
            }
        ]
    },
    config=config,
)

print("Shortlist after Turn 2:")
print(result2["shortlist"])


# Verify final quantity
final_quantity = result2["shortlist"][0]["quantity"]

print("\n========== VERIFICATION ==========")

print("Expected quantity: 8")
print("Actual quantity:", final_quantity)

assert final_quantity == 8, "Quantity merging or persistence failed!"

print("PASS: State persisted and quantities merged correctly.")
