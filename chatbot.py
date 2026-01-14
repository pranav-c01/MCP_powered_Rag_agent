# chatbot.py
from typing import Annotated, TypedDict, List
from operator import add
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, SystemMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from mcp_tools import get_all_tools

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add]

TOOLS = get_all_tools()

def call_model(state: AgentState):
    print("\n--- 🧠 AI is thinking... ---")
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0).bind_tools(TOOLS)
    system = SystemMessage(content="You are a RAG Agent. Use tools to check web or internal docs.")
    response = llm.invoke([system] + state["messages"])
    return {"messages": [response]}

def router(state):
    last_msg = state["messages"][-1]
    if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
        # Loop through tool calls to show the user exactly what's happening
        for tool_call in last_msg.tool_calls:
            tool_name = tool_call['name']
            print(f"--- 🚀 Path Chosen: [{tool_name}] ---")
        return "tools"
    
    print("--- ✅ Final Answer found, exiting loop. ---")
    return END

workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(TOOLS))

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", router, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")
graph_app = workflow.compile()