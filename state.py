from typing import TypedDict, Optional, List


class AgentState(TypedDict):
    """Shared state passed between all agents in the graph."""
    # User input
    user_query: str

    # Planner output
    project_title: str
    project_description: str
    budget_inr: Optional[float]
    domain: str  # e.g., "drone", "IoT", "wearable", etc.
    key_requirements: List[str]

    # Research Agent output
    similar_projects: List[dict]
    tech_stack_suggestions: List[str]
    open_source_references: List[str]

    # Hardware Agent output
    components: List[dict]  # [{name, spec, price_inr, quantity, purpose}]
    wiring_description: str
    total_hardware_cost: float

    # Software Agent output
    architecture_overview: str
    modules: List[dict]  # [{name, description, language, libraries}]
    firmware_structure: str
    code_snippets: List[dict]  # [{filename, language, code}]

    # Budget Agent output
    cost_breakdown: dict  # {hardware, software_tools, misc, total}
    budget_feasible: bool
    budget_notes: str

    # Documentation Agent output
    final_report: str
    development_roadmap: List[dict]  # [{phase, tasks, duration}]
    summary: str
