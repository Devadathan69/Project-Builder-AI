import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a technical documentation specialist.
Compile a comprehensive engineering project report and development roadmap.

The report should be in markdown format, well-structured, professional.
The roadmap should have clear phases with realistic durations.

Respond ONLY with valid JSON, no markdown fences:
{
  "final_report": "# Project Title\\n\\n## Overview\\n...(full markdown report)...",
  "development_roadmap": [
    {
      "phase": "Phase 1: Component Sourcing",
      "tasks": ["Order components from Robu.in", "..."],
      "duration": "1 week"
    }
  ],
  "summary": "One paragraph executive summary"
}"""


@task(name="documentation")
def documentation_agent(state: AgentState) -> AgentState:
    print("\n📄 [Documentation Agent] Generating report and roadmap...")

    llm = ChatOpenAI(model="gpt-4o", temperature=0.4)

    # Build a full context summary for the documentation agent
    components_text = "\n".join(
        f"| {c['name']} | {c['spec']} | {c['quantity']} | ₹{c['unit_price_inr']} | ₹{c['total_price_inr']} | {c['purpose']} |"
        for c in state.get("components", [])
    )

    modules_text = "\n".join(
        f"- **{m['name']}** ({m['language']}): {m['description']} — Libraries: {', '.join(m.get('libraries', []))}"
        for m in state.get("modules", [])
    )

    similar_text = "\n".join(
        f"- {p['name']} ({p['source']}): {p['relevance']}"
        for p in state.get("similar_projects", [])
    )

    cost = state.get("cost_breakdown", {})

    context = f"""
PROJECT: {state['project_title']}
DESCRIPTION: {state['project_description']}
DOMAIN: {state['domain']}
BUDGET: ₹{state.get('budget_inr', 'Not specified')}

KEY REQUIREMENTS:
{chr(10).join(f'- {r}' for r in state.get('key_requirements', []))}

SIMILAR PROJECTS:
{similar_text}

TECH STACK: {', '.join(state.get('tech_stack_suggestions', []))}
OPEN SOURCE REFS: {', '.join(state.get('open_source_references', []))}

HARDWARE BOM:
| Component | Spec | Qty | Unit Price | Total | Purpose |
|-----------|------|-----|-----------|-------|---------|
{components_text}

WIRING:
{state.get('wiring_description', '')}

SOFTWARE ARCHITECTURE:
{state.get('architecture_overview', '')}

MODULES:
{modules_text}

FIRMWARE STRUCTURE:
{state.get('firmware_structure', '')}

COST BREAKDOWN:
- Hardware: ₹{cost.get('hardware_components', 0)}
- Shipping: ₹{cost.get('shipping_and_sourcing', 0)}
- Tools: ₹{cost.get('tools_and_equipment', 0)}
- PCB: ₹{cost.get('pcb_fabrication', 0)}
- Misc: ₹{cost.get('enclosure_and_misc', 0)}
- Contingency: ₹{cost.get('contingency_10pct', 0)}
- TOTAL: ₹{cost.get('total', 0)}
BUDGET FEASIBLE: {state.get('budget_feasible', True)}
BUDGET NOTES: {state.get('budget_notes', '')}

CODE SNIPPETS: {len(state.get('code_snippets', []))} files generated
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=context)
    ]

    response = llm.invoke(messages)
    raw = response.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    data = json.loads(raw)

    print(f"  ✅ Final report generated ({len(data['final_report'])} chars)")
    print(f"  ✅ Roadmap: {len(data['development_roadmap'])} phases")

    return {
        **state,
        "final_report": data["final_report"],
        "development_roadmap": data["development_roadmap"],
        "summary": data["summary"],
    }
