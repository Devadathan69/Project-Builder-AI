import os
import json
from datetime import datetime
from state import AgentState


def slugify(text: str) -> str:
    return text.lower().replace(" ", "_").replace("/", "_")[:40]


def write_outputs(state: AgentState, output_dir: str = "output") -> dict:
    """Write all agent outputs to files. Returns dict of file paths."""
    title_slug = slugify(state.get("project_title", "project"))
    project_dir = os.path.join(output_dir, title_slug)
    os.makedirs(project_dir, exist_ok=True)
    
    prefix = f"{project_dir}/"

    paths = {}

    # 1. Final Report (Markdown)
    report_path = f"{prefix}report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(state.get("final_report", ""))
    paths["report"] = report_path

    # 2. Code Snippets
    code_dir = f"{prefix}code"
    os.makedirs(code_dir, exist_ok=True)
    for snippet in state.get("code_snippets", []):
        fname = snippet.get("filename", "code.txt")
        fpath = os.path.join(code_dir, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(f"// {snippet.get('description', '')}\n\n")
            f.write(snippet.get("code", ""))
    paths["code_dir"] = code_dir

    # 3. BOM as CSV
    bom_path = f"{prefix}bom.csv"
    with open(bom_path, "w", encoding="utf-8") as f:
        f.write("Component,Spec,Quantity,Unit Price (INR),Total Price (INR),Purpose\n")
        for c in state.get("components", []):
            f.write(
                f'"{c["name"]}","{c["spec"]}",{c["quantity"]},{c["unit_price_inr"]},{c["total_price_inr"]},"{c["purpose"]}"\n'
            )
    paths["bom"] = bom_path

    # 4. Full state as JSON (for debugging/integration)
    state_path = f"{prefix}state.json"
    with open(state_path, "w", encoding="utf-8") as f:
        # Convert state to serializable form
        serializable = {k: v for k, v in state.items()}
        json.dump(serializable, f, indent=2, default=str)
    paths["full_state"] = state_path

    return paths


def print_summary(state: AgentState):
    """Print a formatted summary to console."""
    print("\n" + "="*60)
    print(f"🚀 PROJECT: {state.get('project_title', 'N/A')}")
    print("="*60)

    print(f"\n📋 DESCRIPTION:\n{state.get('project_description', '')}")

    print(f"\n🔑 KEY REQUIREMENTS:")
    for r in state.get("key_requirements", []):
        print(f"  • {r}")

    print(f"\n🔧 HARDWARE ({len(state.get('components', []))} components):")
    for c in state.get("components", []):
        print(f"  • {c['name']} x{c['quantity']} — ₹{c['total_price_inr']} ({c['purpose']})")

    print(f"\n💻 SOFTWARE MODULES:")
    for m in state.get("modules", []):
        print(f"  • {m['name']} [{m['language']}]: {m['description'][:60]}...")

    print(f"\n💰 COST BREAKDOWN:")
    cb = state.get("cost_breakdown", {})
    for k, v in cb.items():
        if k != "total":
            print(f"  • {k.replace('_', ' ').title()}: ₹{v}")
    print(f"  ━━━━━━━━━━━━━━━━━━━━")
    print(f"  TOTAL: ₹{cb.get('total', 0)}")
    budget = state.get("budget_inr")
    if budget:
        diff = budget - cb.get("total", 0)
        status = "✅ UNDER BUDGET" if diff >= 0 else "⚠️ OVER BUDGET"
        print(f"  {status} by ₹{abs(diff):.0f}")

    print(f"\n🗺️ DEVELOPMENT ROADMAP:")
    for phase in state.get("development_roadmap", []):
        print(f"  📌 {phase['phase']} ({phase['duration']})")
        for task in phase.get("tasks", [])[:3]:
            print(f"      - {task}")

    print(f"\n📝 SUMMARY:\n{state.get('summary', '')}")
    print("\n" + "="*60)
