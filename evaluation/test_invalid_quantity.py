
import logging

from langchain_core.messages import AIMessage, ToolMessage

from agent.graph import build_agent
from evaluation.fake_model import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


def run_test(quantity, thread_id):

    model = ToolCallingFakeModel(
        responses=[
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "add_to_shortlist",
                        "args": {
                            "product_id": "P-0001",
                            "quantity": quantity,
                        },
                        "id": f"call_quantity_{thread_id}",
                        "type": "tool_call",
                    }
                ],
            ),
            AIMessage(
                content="The requested quantity is invalid. Please enter a positive quantity."
            ),
        ]
    )

    agent = build_agent(model)

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"Add {quantity} units of P-0001."
                }
            ],
            "selected_product": None,
            "shortlist": [],
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        },
    )

    print(f"\nTesting quantity: {quantity}")
    print("Shortlist:", result["shortlist"])

    assert result["shortlist"] == [], (
        f"Invalid quantity {quantity} was accepted!"
    )

    print(f"PASS: Quantity {quantity} rejected.")


if __name__ == "__main__":
    run_test(0, "invalid-quantity-zero")
    run_test(-5, "invalid-quantity-negative")

    print("\nAll invalid quantity tests passed.")