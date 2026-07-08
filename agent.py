# agent.py
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

import db
from llm import build_system_prompt, llm_with_tools
from tools import TOOL_MAP


def run_agent(sender: str, incoming_message: str) -> str:
    system_prompt = build_system_prompt()
    messages = [SystemMessage(system_prompt)]

    # replay this sender's past turns so the model has context (e.g. it remembers
    # proposing a calendar event and is now waiting for a yes/no)
    history = db.get_conversation_history(sender)
    for role, content in history:
        if role == "human":
            messages.append(HumanMessage(content))
        else:
            messages.append(AIMessage(content))

    messages.append(HumanMessage(incoming_message))
    response = llm_with_tools.invoke(messages)
    print(f"🤖🤖🤖 Model response bfror loop: {response} \n\n")

    # agent loop: keep letting the model call tools, see the results, and decide
    # whether it needs to call ANOTHER tool - not just one fixed round.
    # max_iterations is a safety cap so a confused model can't loop forever.
    max_iterations = 5
    iteration = 0
    while response.tool_calls and iteration < max_iterations:
        messages.append(response)
        for call in response.tool_calls:
            print(f"🛠️🛠️🛠️ Tool call: {call} \n\n")
            tool_result = TOOL_MAP[call["name"]].invoke(call["args"])
            print(f"🚩🚩🚩 Tool result: {tool_result} \n\n")
            messages.append(ToolMessage(content=tool_result, tool_call_id=call["id"]))
            print(f"📝📝📝 Messages num{iteration} in loop: {messages} \n")
            
            

        response = llm_with_tools.invoke(messages)
        iteration += 1
        

    reply = response.content

    # persist this turn so the NEXT incoming message from this sender has context
    db.add_conversation_message(sender, "human", incoming_message)
    db.add_conversation_message(sender, "ai", reply)

    return reply
