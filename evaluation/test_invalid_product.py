
import logging

from langchain_core.messages import AIMessage, ToolMessage

from agent.graph import build_agent
from evaluation.fake_model import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


model = ToolCallingFakeModel(
    responses=[
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "add_to_shortlist",
                    "args": {
                        "product_id": "INVALID-ID",
                        "quantity": 2,
                    },
                    "id": "call_invalid_001",
                    "type": "tool_call",
                }
            ],
        ),
        AIMessage(
            content=(
                "Sorry, that product ID could not be found. "
                "Please search for a valid product first."
            )
        ),
    ]
)


agent = build_agent(model)

config = {
    "configurable": {
        "thread_id": "invalid-product-demo-001"
    }
}


result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Add 2 units of INVALID-ID to my shortlist."
            }
        ],
        "selected_product": None,
        "shortlist": [],
    },
    config=config,
)


print("\n========== AGENT RESPONSE ==========")
print(result["messages"][-1].content)


print("\n========== SHORTLIST ==========")
print(result["shortlist"])


print("\n========== TOOL RESULT ==========")

for message in result["messages"]:
    if isinstance(message, ToolMessage):
        print(message.content)


assert result["shortlist"] == [], (
    "Invalid product was incorrectly added!"
)

print("\nPASS: Invalid product was rejected.")
