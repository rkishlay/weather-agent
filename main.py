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
            
            # Use astream_events for token-level streaming
            print(f"\nWeatherBot: ", end="", flush=True)
            
            async def stream_response():
                async for event in graph.astream_events(
                    {"messages": [HumanMessage(content=user_input)]},
                    config,
                    version="v2"
                ):
                    kind = event["event"]
                    # Stream tokens from the chat model
                    if kind == "on_chat_model_stream":
                        content = event["data"]["chunk"].content
                        if content:
                            print(content, end="", flush=True)
            
            # Run the async function
            import asyncio
            asyncio.run(stream_response())
            print()  # New line after streaming

        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
