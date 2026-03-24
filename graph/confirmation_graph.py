"""
Confirmation Agent:This graph manages the mail confirmation process, wires the confirmation agent node into the Langgraph Stategraph
"""

from langgraph.graph import StateGraph, MessagesState,START
from langgraph.prebuilt import ToolNode, tools_condition
from agents.confirmation_agent import create_confirmation_node
from tools.mcp_tools import get_mcp_client,get_gmail_tools

async def build_confirmation_graph():
    client = get_mcp_client()
    gmail_tools = await get_gmail_tools(client)

    if not gmail_tools:
        raise RuntimeError("No gmail tools found in MCP server")
    
    confirmation_node, tools = create_confirmation_node(gmail_tools)

    builder = StateGraph(MessagesState)

    builder.add_node("confirmation",confirmation_node)
    builder.add_node("tools",ToolNode(tools))

    builder.add_edge(START, "confirmation")
    builder.add_conditional_edges("confirmation",tools_condition)
    builder.add_edge("tools","confirmation")

    confirmation_graph = builder.compile()

    return confirmation_graph, client
