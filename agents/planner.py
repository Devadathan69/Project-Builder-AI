import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a senior engineering project planner. 
Your job is to deeply understand a user's engineering project idea and decompose it into structured requirements.

Extract:
1. A concise project title
2. A clear project description (2-3 sentences)
3. Budget in INR (if mentioned, else null)
4. Domain (e.g., drone, IoT wearable, robotics, embedded system, web app, etc.)
5. Key technical requirements (5-8 bullet points)

Respond ONLY with a valid JSON object, no markdown, no explanation:
{
  "project_title": "...",
  "project_description": "...",
  "budget_inr": <number or null>,
  "domain": "...",
  "key_requirements": ["...", "..."]
}"""


@task(name="planner")
def planner_agent(state: AgentState) -> AgentState:
    print("\n🧠 [Planner Agent] Analyzing project idea...")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Project idea: {state['user_query']}")
    ]

    response = llm.invoke(messages)
    raw = response.content.strip()

    # Strip markdown fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    data = json.loads(raw)

    print(f"  ✅ Project: {data['project_title']}")
    print(f"  ✅ Domain: {data['domain']}")
    print(f"  ✅ Budget: ₹{data['budget_inr']}")

    return {
        **state,
        "project_title": data["project_title"],
        "project_description": data["project_description"],
        "budget_inr": data.get("budget_inr"),
        "domain": data["domain"],
        "key_requirements": data["key_requirements"],
    }
