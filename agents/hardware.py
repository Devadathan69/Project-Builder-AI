import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task
from state import AgentState


SYSTEM_PROMPT = """You are a hardware engineer specializing in embedded systems and electronics for Indian maker projects.
You know component prices from Indian suppliers like Robu.in, RoboElements, and local markets.

Given a project description and requirements, provide:
1. A detailed BOM (Bill of Materials) with realistic Indian market prices in INR
2. A wiring/connection description (text-based, clear enough to implement)
3. Total hardware cost

Price guidelines (approximate INR):
- ESP32: ₹350-500, Arduino Nano: ₹200-350, Raspberry Pi Zero 2W: ₹1500-2000
- NEO-6M GPS: ₹350-500, MPU6050 IMU: ₹150-250, DHT22: ₹200
- LoRa SX1278: ₹400-600, SIM800L GSM: ₹400-600
- Li-Po 2200mAh: ₹600-900, BMS module: ₹150-300
- Generic sensors: ₹100-500 each

Respond ONLY with valid JSON, no markdown:
{
  "components": [
    {
      "name": "...",
      "spec": "...",
      "quantity": 1,
      "unit_price_inr": 0,
      "total_price_inr": 0,
      "purpose": "..."
    }
  ],
  "wiring_description": "...",
  "total_hardware_cost": 0
}"""


@task(name="hardware")
def hardware_agent(state: AgentState) -> AgentState:
    print("\n🔧 [Hardware Agent] Selecting components and wiring...")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    context = f"""
Project: {state['project_title']}
Description: {state['project_description']}
Domain: {state['domain']}
Tech Stack Suggestions: {', '.join(state.get('tech_stack_suggestions', []))}
Requirements:
{chr(10).join(f'- {r}' for r in state['key_requirements'])}
Budget constraint: ₹{state.get('budget_inr', 'Not specified')}

Please select components that fit within budget if specified.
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

    print(f"  ✅ {len(data['components'])} components selected")
    print(f"  ✅ Total hardware cost: ₹{data['total_hardware_cost']}")

    return {
        **state,
        "components": data["components"],
        "wiring_description": data["wiring_description"],
        "total_hardware_cost": data["total_hardware_cost"],
    }
