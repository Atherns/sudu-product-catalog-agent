import logging

from langchain_core.messages import AIMessage
from evaluation.fake_model import ToolCallingFakeModel

from agent.graph import build_agent

logging.basicConfig(level=logging.INFO)

model = ToolCallingFakeModel(
    responses=[
        AIMessage(
            content="Hello! I am your Product Catalog Research Assistant."
        )
    ]
)

agent = build_agent(model)

print("Agent created successfully!")

result = agent.invoke(
    {
        "messages": [
            ("user", "Hello!")
        ]
    },
    config={
        "configurable": {
            "thread_id": "test-agent"
        }
    }
)

print("\nAgent response:")
print(result["messages"][-1].content)

print("\nAgent state:")
print("Selected product:", result.get("selected_product"))
print("Shortlist:", result.get("shortlist"))