
import logging

from langchain_core.messages import AIMessage, ToolMessage

from agent.graph import build_agent
from evaluation.fake_model import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


# Simulate the model requesting a product search.
model = ToolCallingFakeModel(
    responses=[
        AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "search_products",
                    "args": {
                        "query": "hex bolt m12 50",
                    },
                    "id": "call_search_001",
                    "type": "tool_call",
                }
            ],
        ),
        AIMessage(
            content=(
                "I found multiple possible matches. "
                "Please review the product choices and select one."
            )
        ),
    ]
)


agent = build_agent(model)

config = {
    "configurable": {
        "thread_id": "clarification-demo-001"
    }
}


result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Find a hex bolt M12 50."
            }
        ],
        "selected_product": None,
        "shortlist": [],
    },
    config=config,
)


print("\n========== AGENT RESPONSE ==========")
print(result["messages"][-1].content)


print("\n========== SEARCH TOOL RESULT ==========")

for message in result["messages"]:
    if isinstance(message, ToolMessage):
        print(message.content)


print("\n========== STATE VERIFICATION ==========")
print("Selected product:", result.get("selected_product"))

assert result.get("selected_product") is None, (
    "The agent should not automatically select an ambiguous product."
)

tool_results = [
    message.content
    for message in result["messages"]
    if isinstance(message, ToolMessage)
]

assert tool_results, "The search tool was not executed."

assert "needs_clarification" in str(tool_results), (
    "Expected the search tool to request clarification."
)

print("PASS: Ambiguous search requires user clarification.")
