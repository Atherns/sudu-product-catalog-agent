
import asyncio
import logging

from langchain_core.messages import AIMessage, ToolMessage

from agent.graph import build_agent
from evaluation.fake_model import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


async def main():

    model = ToolCallingFakeModel(
        responses=[
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "get_product_details",
                        "args": {
                            "product_id": "P-0001",
                        },
                        "id": "call_details_001",
                        "type": "tool_call",
                    }
                ],
            ),
            AIMessage(
                content=(
                    "You selected Hex Bolt M12 x 50mm "
                    "(P-0001). It belongs to Fasteners."
                )
            ),
        ]
    )

    agent = build_agent(model)

    config = {
        "configurable": {
            "thread_id": "selection-demo-001"
        }
    }

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "I choose P-0001."
                }
            ],
            "selected_product": None,
            "shortlist": [],
        },
        config=config,
    )

    print("\n========== AGENT RESPONSE ==========")
    print(result["messages"][-1].content)

    print("\n========== PRODUCT DETAILS ==========")

    selected = result.get("selected_product")
    print(selected)

    print("\n========== TOOL RESULT ==========")

    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            print(message.content)

    assert selected is not None, "Product was not selected."

    assert selected["id"] == "P-0001", (
        "Unexpected product ID."
    )

    assert selected["name"] == "Hex Bolt M12 x 50mm", (
        "Unexpected product name."
    )

    print("\nPASS: Product details retrieved successfully.")


if __name__ == "__main__":
    asyncio.run(main())
