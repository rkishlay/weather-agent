import os
import uuid
import dotenv

# Load environment variables FIRST
dotenv.load_dotenv()

from langchain_core.messages import HumanMessage
from app.graph.workflow import create_graph

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not found in environment or .env file.")
        print("Please add your key to .env and try again.")
        return

    # Initialize Graph
    graph = create_graph()
    
    # Generate a unique thread ID for persistence
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    print("=== LangGraph Weather Agent (Command-based) ===")
    print(f"Session ID: {thread_id}")
    print("Type 'quit' or 'exit' to stop.\n")
    
    while True:
        try:
            user_input = input("User: ")
            if user_input.lower() in ["quit", "exit"]:
                print("Goodbye!")
                break
            
            # Stream events
            events = graph.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config,
                stream_mode="values"
            )
            
            for event in events:
                messages = event.get("messages")
                if messages:
                    last_msg = messages[-1]
                    # Only print the final AI response (not tool calls, not tool outputs)
                    if last_msg.type == "ai" and not last_msg.tool_calls:
                         print(f"\nKakaJi: {last_msg.content}")
                         
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
