# graph.py

import sqlite3  # Provides the SQLite database connection

from langgraph.checkpoint.sqlite import SqliteSaver  # Persists graph state in SQLite
from langgraph.graph import END, StateGraph  # Builds a graph that shares a state
from langgraph.prebuilt import ToolNode  # Executes tool calls

from graph_state import AgentState  # Defines the graph state's structure
from llm import llm_with_tools  # LLM with the available tools attached
from tools import SAFE_TOOLS, SENSITIVE_TOOL_NAMES, SENSITIVE_TOOLS  # Tools split by risk level


CHECKPOINT_DB_PATH = "checkpoints.db"  # Database file for saved graph states

checkpointer_conn = sqlite3.connect(
    CHECKPOINT_DB_PATH,
    check_same_thread=False  # Allows the connection to be used across FastAPI threads
)

checkpointer = SqliteSaver(checkpointer_conn)  # Creates the LangGraph state saver


def call_model(state: AgentState) -> dict:  # Node that sends the current state to the LLM
    print(f"🤖🤖🤖 call_model sees {len(state['messages'])} messages, last one: {state['messages'][-1]}\n\n")
    response = llm_with_tools.invoke(state["messages"])  # Send the full message history
    print(f"🤖🔫🔫🔫 call_model response: {response}ֿ\n\n")
    return {"messages": [response]}  # Append the model's reply to the state


safe_tool_node = ToolNode(SAFE_TOOLS)  # Executes non-destructive tool calls right away
sensitive_tool_node = ToolNode(SENSITIVE_TOOLS)  # Executes tool calls that need human confirmation first


def route_after_agent(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if not last_message.tool_calls:
        return END

    for call in last_message.tool_calls:
        if call["name"] in SENSITIVE_TOOL_NAMES:
            return "sensitive_tools"

    return "safe_tools"


graph_builder = StateGraph(AgentState)  # Create a graph using AgentState

graph_builder.add_node("agent", call_model)  # Register the LLM node
graph_builder.add_node("safe_tools", safe_tool_node)  # Register the safe tools node
graph_builder.add_node("sensitive_tools", sensitive_tool_node)  # Register the sensitive tools node

graph_builder.set_entry_point("agent")  # Start every graph run at the LLM node

graph_builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {"safe_tools": "safe_tools", "sensitive_tools": "sensitive_tools", END: END},  # Lets the graph (and its visualizer) know all possible destinations upfront
)

graph_builder.add_edge("safe_tools", "agent")  # Return to the LLM after safe tool execution
graph_builder.add_edge("sensitive_tools", "agent")  # Return to the LLM after sensitive tool execution

compiled_graph = graph_builder.compile(  # Build the runnable graph with persistent state
    checkpointer=checkpointer,
    interrupt_before=["sensitive_tools"],  # Pause here until code explicitly resumes
)



#                ┌───────────────┐
#                │     agent     │
#                │  call_model   │
#                └───────┬───────┘
#                        │
#                route_after_agent
#                        │
#         ┌──────────────┼──────────────┐
#         │              │              │
#    no tool_calls   safe tool call   sensitive tool call
#         │              │              │
#         ▼              ▼              ▼
#        END      ┌─────────────┐  ┌──────────────────┐
#                  │ safe_tools  │  │ sensitive_tools   │
#                  │  ToolNode   │  │  ToolNode         │
#                  └──────┬──────┘  └─────────┬─────────┘
#                         │                   │
#                         │        interrupt_before pauses HERE
#                         │        until code calls invoke(None, ...)
#                         │                   │
#                         └────────► agent ◄──┘