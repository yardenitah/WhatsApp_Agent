# agent.py
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from graph import compiled_graph
from llm import build_system_prompt

SYSTEM_MESSAGE_ID = "system_prompt"
CONFIRMATION_WORDS = ["כן", "מאשר", "אישור", "בטוח", "אוקי", "טוב", "yes", "ok"]


def _is_confirmation(text: str) -> bool:
    stripped_text = text.strip()
    for word in CONFIRMATION_WORDS:
        if word in stripped_text:
            return True
    return False


def run_agent(sender: str, incoming_message: str) -> str:
    config = {"configurable": {"thread_id": sender}}
    human_message = HumanMessage(incoming_message)

    pending_state = compiled_graph.get_state(config)
    is_paused = "sensitive_tools" in pending_state.next

    if is_paused and _is_confirmation(incoming_message):
        # human said yes: resume immediately so the paused sensitive tool call
        # actually runs - we deliberately do NOT call update_state first here,
        # since any state update gets attributed to the "agent" node and would
        # re-trigger route_after_agent on our injected message (which has no
        # tool_calls), crashing before the real pending tool call can run
        result = compiled_graph.invoke(None, config=config)
    elif is_paused:
        # human did not confirm: fake a rejected tool result instead of running it,
        # so the graph can safely move past the paused node without executing it
        # the ToolMessage(s) must come immediately after the AIMessage that
        # requested them (OpenAI's API rejects anything in between), so the
        # human's rejection text is appended AFTER them, not before
        last_message = pending_state.values["messages"][-1]
        cancel_messages = []
        for call in last_message.tool_calls:
            cancel_messages.append(ToolMessage(content="הפעולה בוטלה - המשתמש לא אישר", tool_call_id=call["id"]))
        cancel_messages.append(human_message)
        compiled_graph.update_state(config, {"messages": cancel_messages}, as_node="sensitive_tools")
        result = compiled_graph.invoke(None, config=config)
    else:
        system_prompt = build_system_prompt()
        system_message = SystemMessage(system_prompt, id=SYSTEM_MESSAGE_ID)
        result = compiled_graph.invoke({"messages": [system_message, human_message]}, config=config)

    print(f"📝 📝 📝 Full state after invoke ({len(result['messages'])} messages):")
    for msg in result["messages"]:
        print(f"  {msg}")

    # if this invoke landed us paused right before a sensitive tool call, the
    # last message is often an empty-content tool-call request (no visible text
    # for the user) - build our own confirmation prompt instead of an empty reply
    current_state = compiled_graph.get_state(config)
    if "sensitive_tools" in current_state.next:
        reply = "אתה בטוח שברצונך לבצע את הפעולה? השב 'כן' לאישור, או כל דבר אחר כדי לבטל."
    else:
        reply = result["messages"][-1].content

    return reply
