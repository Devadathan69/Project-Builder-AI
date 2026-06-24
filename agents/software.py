import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a senior embedded systems and software architect.
Given a hardware project's components and requirements, design:
1. High-level architecture overview (2-3 sentences)
2. Software/firmware modules with responsibilities
3. Firmware structure description (main loop, interrupts, tasks)
4. 2-3 actual code snippets (C/C++ for microcontrollers, Python for RPi, etc.)

Respond ONLY with valid JSON, no markdown:
{
  "architecture_overview": "...",
  "modules": [
    {
      "name": "...",
      "description": "...",
      "language": "C++",
      "libraries": ["..."]
    }
  ],
  "firmware_structure": "...",
  "code_snippets": [
    {
      "filename": "main.cpp",
      "language": "cpp",
      "description": "...",
      "code": "// actual code here\\n..."
    }
  ]
}"""


@task(name="software")
def software_agent(state: AgentState) -> AgentState:
    print("\n💻 [Software Agent] Designing code architecture...")

    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)  # Use 4o for better code

    components_summary = "\n".join(
        f"- {c['name']} ({c['spec']}): {c['purpose']}"
        for c in state.get("components", [])
    )

    context = f"""
Project: {state['project_title']}
Description: {state['project_description']}
Domain: {state['domain']}

Hardware Components:
{components_summary}

Tech Stack Suggestions: {', '.join(state.get('tech_stack_suggestions', []))}

Requirements:
{chr(10).join(f'- {r}' for r in state['key_requirements'])}

Wiring context: {state.get('wiring_description', '')[:500]}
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

    print(f"  ✅ {len(data['modules'])} software modules designed")
    print(f"  ✅ {len(data['code_snippets'])} code snippets generated")

    return {
        **state,
        "architecture_overview": data["architecture_overview"],
        "modules": data["modules"],
        "firmware_structure": data["firmware_structure"],
        "code_snippets": data["code_snippets"],
    }
