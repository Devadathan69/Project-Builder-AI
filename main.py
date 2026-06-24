"""
Engineering Project Builder Agent
==================================
A multi-agent LangGraph pipeline that turns a project idea into:
  - Parts list (BOM)
  - Wiring description
  - Firmware/code architecture + snippets
  - Cost breakdown
  - Development roadmap
  - Full markdown report

Usage:
  python main.py
  python main.py --query "Build an autonomous drone under ₹15,000"
  python main.py --query "..." --no-save   (skip file output)

Requires:
  OPENAI_API_KEY in environment or .env file
"""

import os
import sys
import argparse
import uuid
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

# Validate API key early
if not os.getenv("OPENAI_API_KEY"):
    print("❌ OPENAI_API_KEY not found. Set it in .env or environment.")
    sys.exit(1)

from netra import Netra
from netra.instrumentation.instruments import InstrumentSet

Netra.init(
    app_name="engineering-project-builder-agent",
    environment="production",
    headers=f"x-api-key={os.getenv('NETRA_API_KEY')}" if os.getenv("NETRA_API_KEY") else None,
    trace_content=True,
    instruments={InstrumentSet.OPENAI, InstrumentSet.LANGCHAIN},
)

# pyrefly: ignore [missing-import]
from graph import build_graph
# pyrefly: ignore [missing-import]
from utils.output_writer import write_outputs, print_summary



EXAMPLE_QUERIES = [
    "Build an autonomous drone under ₹15,000",
    "Create a smart irrigation system with soil moisture sensing under ₹5,000",
    "Build a wearable heart rate and SpO2 monitor using ESP32 under ₹2,000",
    "Design a LoRa-based forest fire detection system under ₹8,000",
]

from netra.decorators import workflow

@workflow(name="engineering-project-builder")
def run_agent(query: str, save_output: bool = True) -> dict:
    """Run the full engineering agent pipeline."""

    print("\n" + "="*60)
    print("🤖 Engineering Project Builder Agent")
    print("="*60)
    print(f"📥 Query: {query}")
    print("="*60)

    # Initialize state
    initial_state = {
        "user_query": query,
        "project_title": "",
        "project_description": "",
        "budget_inr": None,
        "domain": "",
        "key_requirements": [],
        "similar_projects": [],
        "tech_stack_suggestions": [],
        "open_source_references": [],
        "components": [],
        "wiring_description": "",
        "total_hardware_cost": 0.0,
        "architecture_overview": "",
        "modules": [],
        "firmware_structure": "",
        "code_snippets": [],
        "cost_breakdown": {},
        "budget_feasible": True,
        "budget_notes": "",
        "final_report": "",
        "development_roadmap": [],
        "summary": "",
    }

    # Build and run graph
    graph = build_graph()
    final_state = graph.invoke(initial_state)

    # Print summary to console
    print_summary(final_state)

    # Save outputs
    if save_output:
        paths = write_outputs(final_state, output_dir="output")
        print(f"\n📁 Files saved:")
        for kind, path in paths.items():
            print(f"  • {kind}: {path}")

    return final_state


def main():
    parser = argparse.ArgumentParser(description="Engineering Project Builder Agent")
    parser.add_argument(
        "--query", "-q",
        type=str,
        default=None,
        help="Project idea to build (e.g., 'Build an autonomous drone under ₹15,000')"
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save output files"
    )
    parser.add_argument(
        "--example",
        type=int,
        default=None,
        help=f"Use an example query (0-{len(EXAMPLE_QUERIES)-1})"
    )

    args = parser.parse_args()

    # Determine query
    if args.example is not None:
        query = EXAMPLE_QUERIES[args.example % len(EXAMPLE_QUERIES)]
    elif args.query:
        query = args.query
    else:
        # Interactive mode
        print("\n🤖 Engineering Project Builder Agent")
        print("-" * 40)
        print("Example queries:")
        for i, q in enumerate(EXAMPLE_QUERIES):
            print(f"  [{i}] {q}")
        print()
        query = input("Enter your project idea (or number for example): ").strip()
        if query.isdigit():
            query = EXAMPLE_QUERIES[int(query) % len(EXAMPLE_QUERIES)]

    run_agent(query, save_output=not args.no_save)


if __name__ == "__main__":
    main()
