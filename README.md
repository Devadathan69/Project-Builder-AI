# Engineering Project Builder Agent
> A LangGraph multi-agent pipeline that turns a project idea into a full engineering spec.

## Architecture

```
Input Query
    ↓
🧠 Planner Agent       → Extracts title, domain, requirements, budget
    ↓
🔍 Research Agent      → Finds similar projects, tech stacks, OSS refs
    ↓
🔧 Hardware Agent      → Selects components (BOM) with Indian market prices
    ↓
💻 Software Agent      → Designs architecture, modules, code snippets
    ↓
💰 Budget Agent        → Full cost breakdown, feasibility check
    ↓
📄 Documentation Agent → Markdown report, development roadmap
    ↓
Output Files (output/)
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

## Usage

```bash
# Interactive mode
python main.py

# With a query
python main.py --query "Build an autonomous drone under ₹15,000"

# Use a built-in example
python main.py --example 0

# Skip saving files
python main.py --query "..." --no-save
```

## Output Files (saved to `output/[project_name]/`)

| File | Description |
|------|-------------|
| `report.md` | Full engineering report in Markdown |
| `bom.csv` | Bill of Materials as CSV |
| `code/` | Directory with all generated code files |
| `state.json` | Full agent state for debugging/integration |

## Models Used

| Agent | Model | Reason |
|-------|-------|--------|
| Planner | gpt-4o-mini | Fast structured extraction |
| Research | gpt-4o-mini | Knowledge-heavy, cost-efficient |
| Hardware | gpt-4o-mini | Structured BOM generation |
| Software | gpt-4o | Better code quality |
| Budget | gpt-4o-mini | Simple arithmetic + reasoning |
| Documentation | gpt-4o | Best prose + report quality |

## Extending

To add a new agent:
1. Create `agents/your_agent.py` with a function `your_agent(state: AgentState) -> AgentState`
2. Add it as a node in `graph.py`: `builder.add_node("your_agent", your_agent)`
3. Wire it with `builder.add_edge(...)`
