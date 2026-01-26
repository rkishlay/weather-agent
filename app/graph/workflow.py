from langgraph.graph import StateGraph, START
from langgraph.checkpoint.memory import MemorySaver

from app.state import AgentState
from app.graph.nodes import agent_node, custom_tool_node

def create_graph():
    """
    Constructs the StateGraph with Command-based routing.
    """
    builder = StateGraph(AgentState)
    
    # Add Nodes
    # Note: Routing is handled within the nodes via Command(goto=...),
    # so we don't need complex `add_conditional_edges`.
    builder.add_node("agent", agent_node)
    builder.add_node("tools", custom_tool_node)
    
    # Set Entry Point
    builder.add_edge(START, "agent")
    
    # Compile with persistence
    checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=checkpointer)
    
    return graph
