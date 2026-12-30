import asyncio

from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from agent.state import AgentState

from tools.product_tools import (
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
)


tools = [
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
]

# Build a small graph to execute our tools.
builder = StateGraph(AgentState)

builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "tools")
builder.add_edge("tools", END)

graph = builder.compile()


async def run_tool(tool_name, args, shortlist=None):

    result = await graph.ainvoke({
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": tool_name,
                        "args": args,
                        "id": f"call_{tool_name}",
                        "type": "tool_call",
                    }
                ],
            )
        ],
        "selected_product": None,
        "shortlist": shortlist or [],
    })

    print("Tool result:", result["messages"][-1].content)
    print("Updated shortlist:", result.get("shortlist"))
    print("Selected product:", result.get("selected_product"))


async def main():

    print("\n========== TEST 1: ADD PRODUCT ==========")

    await run_tool(
        "add_to_shortlist",
        {"product_id": "P-0001", "quantity": 5},
    )

    print("\n========== TEST 2: VIEW SHORTLIST ==========")

    await run_tool(
        "view_shortlist",
        {},
        [
            {
                "product_id": "P-0001",
                "name": "Hex Bolt M12 x 50mm",
                "code": "FST-HB-M12X50",
                "quantity": 5,
            }
        ],
    )

    print("\n========== TEST 3: INVALID PRODUCT ==========")

    await run_tool(
        "add_to_shortlist",
        {"product_id": "INVALID-ID", "quantity": 2},
    )

    print("\n========== TEST 4: GET PRODUCT DETAILS ==========")

    await run_tool(
        "get_product_details",
        {"product_id": "P-0001"},
    )


if __name__ == "__main__":
    asyncio.run(main())