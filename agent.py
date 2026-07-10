# agent.py
from langchain_core.messages import HumanMessage, SystemMessage

from graph import compiled_graph
from llm import build_system_prompt

SYSTEM_MESSAGE_ID = "system_prompt"


def run_agent(sender: str, incoming_message: str) -> str:
    system_prompt = build_system_prompt()
    system_message = SystemMessage(system_prompt, id=SYSTEM_MESSAGE_ID)
    human_message = HumanMessage(incoming_message)

    config = {"configurable": {"thread_id": sender}}
    result = compiled_graph.invoke({"messages": [system_message, human_message]}, config=config)

    reply = result["messages"][-1].content
    return reply
