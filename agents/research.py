import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a research engineer with deep knowledge of open source engineering projects, 
GitHub repositories, academic papers, and maker community builds.

Given a project title, description, domain, and requirements — provide:
1. 3-4 similar existing projects (real or highly plausible ones from Instructables, Hackaday, GitHub, ArXiv)
2. Recommended tech stack (frameworks, protocols, libraries)
3. Useful open source references / repos

Respond ONLY with valid JSON, no markdown:
{
  "similar_projects": [
    {"name": "...", "source": "...", "relevance": "..."}
  ],
  "tech_stack_suggestions": ["...", "..."],
  "open_source_references": ["https://github.com/...", "..."]
}"""


@task(name="research")
def research_agent(state: AgentState) -> AgentState:
    print("\n🔍 [Research Agent] Searching for similar projects and tech stacks...")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.4)

    context = f"""
Project: {state['project_title']}
Description: {state['project_description']}
Domain: {state['domain']}
Requirements:
{chr(10).join(f'- {r}' for r in state['key_requirements'])}
Budget: ₹{state.get('budget_inr', 'Not specified')}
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

    print(f"  ✅ Found {len(data['similar_projects'])} similar projects")
    print(f"  ✅ Tech stack: {', '.join(data['tech_stack_suggestions'][:3])}...")

    return {
        **state,
        "similar_projects": data["similar_projects"],
        "tech_stack_suggestions": data["tech_stack_suggestions"],
        "open_source_references": data["open_source_references"],
    }
