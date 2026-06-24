from langgraph.graph import StateGraph, END
from state import AgentState
from agents.planner import planner_agent
from agents.research import research_agent
from agents.hardware import hardware_agent
from agents.software import software_agent
from agents.budget import budget_agent
from documentation import documentation_agent


def build_graph() -> StateGraph:
    """Build and compile the Engineering Project Builder LangGraph."""

    builder = StateGraph(AgentState)

    # Add all agent nodes
    builder.add_node("planner", planner_agent)
    builder.add_node("research", research_agent)
    builder.add_node("hardware", hardware_agent)
    builder.add_node("software", software_agent)
    builder.add_node("budget", budget_agent)
    builder.add_node("documentation", documentation_agent)

    # Linear pipeline edges
    builder.set_entry_point("planner")
    builder.add_edge("planner", "research")
    builder.add_edge("research", "hardware")
    builder.add_edge("hardware", "software")
    builder.add_edge("software", "budget")
    builder.add_edge("budget", "documentation")
    builder.add_edge("documentation", END)

    return builder.compile()


def get_graph_mermaid() -> str:
    """Return Mermaid diagram string for the graph."""
    return """
graph TD
    A[🧠 Planner Agent] --> B[🔍 Research Agent]
    B --> C[🔧 Hardware Agent]
    C --> D[💻 Software Agent]
    D --> E[💰 Budget Agent]
    E --> F[📄 Documentation Agent]
    F --> G[✅ Final Output]
    
    style A fill:#4A90D9,color:#fff
    style B fill:#7B68EE,color:#fff
    style C fill:#FF6B6B,color:#fff
    style D fill:#4ECDC4,color:#fff
    style E fill:#FFD93D,color:#000
    style F fill:#6BCB77,color:#fff
    style G fill:#2ECC71,color:#fff
"""
