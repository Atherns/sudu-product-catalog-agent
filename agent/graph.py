
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState
from agent.prompts import SYSTEM_PROMPT
from agent.middleware import ModelCallLoggingMiddleware

from tools.product_tools import (
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
)


TOOLS = [
    search_products,
    get_product_details,
    add_to_shortlist,
    view_shortlist,
]


def build_agent(model):
    """
    Build the Product Catalog Research Agent.

    MemorySaver preserves conversation state across
    multiple invocations using the same thread_id.
    """

    checkpointer = MemorySaver()

    agent = create_agent(
        model=model,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            ModelCallLoggingMiddleware(),
        ],
        state_schema=AgentState,
        checkpointer=checkpointer,
    )

    return agent
