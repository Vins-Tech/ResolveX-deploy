import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from agent.prompt import SYSTEM_PROMPT

from agent.tools import (
    verify_ride,
    fetch_policies,
    fetch_faqs,
    arrange_immediate_call,
    schedule_call,
    warn_driver,
    end_conversation
)

# ── Tools ──
tools = [
    verify_ride,
    fetch_policies,
    fetch_faqs,
    arrange_immediate_call,
    schedule_call,
    warn_driver,
    end_conversation
]

# ── LLM ──
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)
llm_with_tools = llm.bind_tools(tools)

# ── Agent Node ──
def agent_node(state: MessagesState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# ── Build Graph ──
def build_agent():
    graph = StateGraph(MessagesState)

    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    memory = MemorySaver()
    return graph.compile(
        checkpointer=memory,
        name="ResolveX"
    )

agent = build_agent()
