# graph.py

import sqlite3  # Provides the SQLite database connection

from langgraph.checkpoint.sqlite import SqliteSaver  # Persists graph state in SQLite
from langgraph.graph import StateGraph  # Builds a graph that shares a state
from langgraph.prebuilt import ToolNode, tools_condition  # Executes tools and routes tool calls

from graph_state import AgentState  # Defines the graph state's structure
from llm import llm_with_tools  # LLM with the available tools attached
from tools import TOOLS  # List of tools the agent can execute


CHECKPOINT_DB_PATH = "checkpoints.db"  # Database file for saved graph states

checkpointer_conn = sqlite3.connect(
    CHECKPOINT_DB_PATH,
    check_same_thread=False  # Allows the connection to be used across FastAPI threads
)

checkpointer = SqliteSaver(checkpointer_conn)  # Creates the LangGraph state saver


def call_model(state: AgentState) -> dict:  # Node that sends the current state to the LLM
    response = llm_with_tools.invoke(state["messages"])  # Send the full message history
    return {"messages": [response]}  # Append the model's reply to the state


tool_node = ToolNode(TOOLS)  # Node that executes tool calls requested by the LLM


graph_builder = StateGraph(AgentState)  # Create a graph using AgentState

graph_builder.add_node("agent", call_model)  # Register the LLM node
graph_builder.add_node("tools", tool_node)  # Register the tools node

graph_builder.set_entry_point("agent")  # Start every graph run at the LLM node

graph_builder.add_conditional_edges(
    "agent",
    tools_condition  # Go to tools when requested; otherwise end the graph
)

graph_builder.add_edge("tools", "agent")  # Return to the LLM after tool execution

compiled_graph = graph_builder.compile(  # Build the runnable graph with persistent state
    checkpointer=checkpointer
)



#           ┌───────────────┐
#           │     agent     │
#           │  call_model   │
#           └───────┬───────┘
#                   │
#           tools_condition
#                   │
#           ┌───────┴────────┐
#           │                │
#      יש tool_calls      אין tool_calls
#           │                │
#           ▼                ▼
#    ┌─────────────┐        END
#    │    tools    │
#    │  ToolNode   │
#    └──────┬──────┘
#           │
#           └──────────────→ agent