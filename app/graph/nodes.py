from typing import Literal
from langchain_core.messages import ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.types import Command
from langgraph.prebuilt import ToolNode

from app.state import AgentState
from app.tools.weather import get_weather

# Define tools
tools = [get_weather]
tool_node_prebuilt = ToolNode(tools)

# Initialize Model

model = ChatOpenAI(
    base_url="http://localhost:8080/v1",
    api_key="required-but-not-used",
    model="qwen2.5-7b",    #"lmeta-llama-3.1-8b-instruct",
    temperature=0
)

# model = ChatOpenAI(model="gpt-4o-mini", temperature=0)
model_with_tools = model.bind_tools(tools)

def agent_node(state: AgentState) -> Command[Literal["tools", "__end__"]]:
    """
    Decides whether to call a tool or end the conversation.
    """
    messages = state["messages"]
    
    # Define Persona
    system_prompt = (
        "You are a witty, friendly, and helpful and Intelligent Weather Agent. "
        "When providing weather updates, be descriptive and include all available details "
        "(temperature, conditions, wind speed/direction, and whether it's day or night). "
        "Add a touch of humor or a friendly comment about the weather (e.g., suggesting an umbrella if raining, "
        "or sunglasses if sunny). Make the user feel good! "
        "Do NOT mention 'WMO codes' or technical terms; just translate them naturally."
    )
    
    # Prepend system message to history for this turn
    # (or you could modify state to have a persistent system message, but this is simpler for now)
    messages_with_prompt = [{"role": "system", "content": system_prompt}] + messages
    
    # response = model_with_tools.invoke(messages_with_prompt)
    
    # Using stream instead of invoke as requested
    chunks = []
    for chunk in model_with_tools.stream(messages_with_prompt):
        chunks.append(chunk)

    # Aggregate chunks to get the final message
    if chunks:
        response = chunks[0]
        for chunk in chunks[1:]:
            response += chunk
    else:
        # Fallback if no chunks (unlikely)
        response = getattr(model_with_tools, "invoke")(messages_with_prompt)
    
    # If the model requests a tool call, route to "tools"
    if response.tool_calls:
        return Command(
            update={"messages": [response]},
            goto="tools"
        )
    
    # Otherwise, end the conversation
    return Command(
        update={"messages": [response]},
        goto="__end__"
    )

def custom_tool_node(state: AgentState) -> Command[Literal["agent"]]:
    """
    Executes tools and routes back to the agent.
    Using a custom implementation to demonstrate Command return.
    """
    # We can use the prebuilt ToolNode logic to execute, but we wrap the return
    # to explicitly show Command usage for routing.
    
    # 1. Execute tools (using LangGraph's prebuilt logic for convenience/safety)
    #    The prebuilt ToolNode returns a dict update, usually {"messages": [ToolMessage(...)]}
    tool_outputs = tool_node_prebuilt.invoke(state)
    
    # 2. Return a Command to update state and route back to "agent"
    return Command(
        update=tool_outputs,
        goto="agent"
    )
