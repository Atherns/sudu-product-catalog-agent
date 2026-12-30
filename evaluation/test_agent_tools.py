import logging

from langchain_core.messages import AIMessage

from agent.graph import build_agent

from evaluation.test_agent import ToolCallingFakeModel


logging.basicConfig(level=logging.INFO)


# Simulate the model requesting add_to_shortlist.
model = ToolCallingFakeModel(
    responses=[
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
        AIMessage(
            content="Successfully added 5 units of Hex Bolt M12 x 50mm to your shortlist."
        ),
    ]
)


agent = build_agent(model)

print("Agent created successfully!")

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Add 5 units of P-0001 to my shortlist."
        }
    ],
    "selected_product": None,
    "shortlist": [],
})


print("\nAgent response:")
print(result["messages"][-1].content)

print("\nFinal shortlist:")
print(result["shortlist"])