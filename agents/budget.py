import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a project cost analyst specializing in Indian maker/engineering projects.
Given hardware costs and project details, produce a complete cost breakdown including hidden costs.

Consider: shipping, tools, prototyping wastage, software licenses (if any), PCB fabrication, enclosures.

Respond ONLY with valid JSON, no markdown:
{
  "cost_breakdown": {
    "hardware_components": 0,
    "shipping_and_sourcing": 0,
    "tools_and_equipment": 0,
    "pcb_fabrication": 0,
    "enclosure_and_misc": 0,
    "contingency_10pct": 0,
    "total": 0
  },
  "budget_feasible": true,
  "budget_notes": "...",
  "cost_optimization_tips": ["...", "..."]
}"""


@task(name="budget")
def budget_agent(state: AgentState) -> AgentState:
    print("\n💰 [Budget Agent] Estimating costs...")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)

    components_text = "\n".join(
        f"- {c['name']} x{c['quantity']}: ₹{c['total_price_inr']}"
        for c in state.get("components", [])
    )

    context = f"""
Project: {state['project_title']}
Domain: {state['domain']}
User Budget: ₹{state.get('budget_inr', 'Not specified')}

Hardware BOM total: ₹{state.get('total_hardware_cost', 0)}
Components:
{components_text}

Is this a prototype or production build?
Domain complexity: {state['domain']}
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

    feasible = data["budget_feasible"]
    total = data["cost_breakdown"]["total"]
    budget = state.get("budget_inr")

    print(f"  ✅ Total estimated cost: ₹{total}")
    print(f"  {'✅' if feasible else '⚠️'} Budget feasible: {feasible}")
    if budget:
        diff = budget - total
        print(f"  {'✅ Under budget by' if diff >= 0 else '⚠️ Over budget by'} ₹{abs(diff):.0f}")

    return {
        **state,
        "cost_breakdown": data["cost_breakdown"],
        "budget_feasible": data["budget_feasible"],
        "budget_notes": data["budget_notes"],
    }
