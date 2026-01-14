# main.py
import asyncio
from langchain_core.messages import HumanMessage
from chatbot import graph_app

async def main():
    print("🤖 Agent Ready. (Type 'exit' to quit)")
    state = {"messages": []}
    
    while True:
        txt = input("\nYou: ")
        if txt.lower() in ["exit", "quit"]: break
        
        state["messages"].append(HumanMessage(content=txt))
        
        # This will now trigger the print statements in chatbot.py as it runs
        result = await asyncio.to_thread(graph_app.invoke, state)
        
        # Update the session state
        state = result 
        
        # Final answer is always the last message
        print(f"\nBot: {result['messages'][-1].content}")

if __name__ == "__main__":
    asyncio.run(main())