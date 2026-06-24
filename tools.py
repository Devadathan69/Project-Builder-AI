import os
import json
import uuid
import subprocess
import requests
from bs4 import BeautifulSoup
from langchain_core.tools import tool
from duckduckgo_search import DDGS
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from netra.decorators import task

from graph import build_graph
from utils.output_writer import write_outputs

@tool
@task(name="save_memory")
def save_memory(fact: str) -> str:
    """Save an important fact or preference about the user or project into persistent memory.
    Use this to remember things the user explicitly tells you or important context.
    """
    memories_file = "memories.json"
    memories = []
    if os.path.exists(memories_file):
        with open(memories_file, "r") as f:
            memories = json.load(f)
            
    memories.append({
        "id": str(uuid.uuid4()),
        "content": fact
    })
    
    with open(memories_file, "w") as f:
        json.dump(memories, f)
        
    return f"Saved memory: {fact}"


def run_search(query: str) -> str:
    results = DDGS().text(query, max_results=5)
    return "\n".join([f"{r['title']}: {r['body']} ({r['href']})" for r in results])

@tool
@task(name="web_search")
def web_search(query: str) -> str:
    """Search the web for general information, open source references, or tech stacks."""
    try:
        return run_search(query)
    except Exception as e:
        return f"Error performing web search: {str(e)}"

@tool
@task(name="reddit_search")
def reddit_search(query: str) -> str:
    """Search Reddit for user discussions, opinions, or DIY projects."""
    try:
        reddit_query = f"site:reddit.com {query}"
        return run_search(reddit_query)
    except Exception as e:
        return f"Error performing Reddit search: {str(e)}"

@tool
@task(name="market_analysis")
def market_analysis(query: str) -> str:
    """Perform a comprehensive market analysis for a startup or engineering project idea.
    Provides competitor analysis, target audience, and potential monetization strategies.
    """
    try:
        # First gather some search data
        search_results = run_search(f"market analysis competitors startups {query}")
        
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
        sys_msg = SystemMessage(
            content="You are an expert startup analyst. Based on the user's idea and the provided search results, provide a concise market analysis. Include: 1) Target Audience 2) Key Competitors 3) Market Trends 4) Monetization Strategies."
        )
        user_msg = HumanMessage(
            content=f"Idea: {query}\n\nSearch Context:\n{search_results}"
        )
        response = llm.invoke([sys_msg, user_msg])
        return response.content
    except Exception as e:
        return f"Error performing market analysis: {str(e)}"

@tool
@task(name="generate_engineering_spec")
def generate_engineering_spec(project_idea: str) -> str:
    """Use this tool when the user explicitly wants to generate a full engineering project spec, including BOM (Bill of Materials), architecture, and a detailed markdown report. 
    Do NOT use this tool for casual conversation, market analysis, or web searching.
    """
    try:
        print(f"\n🚀 Starting full engineering spec pipeline for: {project_idea}")
        
        # Initialize state for the linear pipeline
        initial_state = {
            "user_query": project_idea,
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
        
        # Build and run the existing sequential graph
        pipeline = build_graph()
        final_state = pipeline.invoke(initial_state)
        
        # Save the outputs to the filesystem so they appear in the UI
        write_outputs(final_state, output_dir="output")
        
        title = final_state.get('project_title', 'Project')
        
        return f"✅ Successfully generated the full engineering spec for '{title}'. The report and code have been saved to the output directory. You can tell the user they can view it in the UI."
    except Exception as e:
        return f"Error generating engineering spec: {str(e)}"

@tool
@task(name="github_search")
def github_search(query: str) -> str:
    """Search GitHub for repositories, code, or open-source reference implementations."""
    try:
        github_query = f"site:github.com {query}"
        return run_search(github_query)
    except Exception as e:
        return f"Error performing GitHub search: {str(e)}"

@tool
@task(name="delete_memory")
def delete_memory(memory_id: str) -> str:
    """Delete a memory from the agent's persistent memory using its ID. Use this when a memory is outdated or incorrect."""
    memories_file = "memories.json"
    if not os.path.exists(memories_file):
        return "No memories found."
        
    with open(memories_file, "r") as f:
        memories = json.load(f)
        
    filtered = [m for m in memories if m["id"] != memory_id]
    if len(filtered) == len(memories):
        return f"Memory with ID {memory_id} not found."
        
    with open(memories_file, "w") as f:
        json.dump(filtered, f)
        
    return f"Deleted memory {memory_id} successfully."

@tool
@task(name="read_project_file")
def read_project_file(project_slug: str, filename: str) -> str:
    """Read a specific file from a generated project's output directory. 
    Use this to read the current state of a file before editing it.
    Example: project_slug='smart_crop_monitoring_system', filename='code/main.py' or 'report.md'
    """
    filepath = os.path.join("output", project_slug, filename)
    if not os.path.exists(filepath):
        return f"File not found: {filepath}"
        
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@tool
@task(name="edit_project_file")
def edit_project_file(project_slug: str, filename: str, new_content: str) -> str:
    """Write or overwrite a specific file in a generated project's output directory.
    Use this to update code or markdown reports iteratively based on user feedback.
    """
    filepath = os.path.join("output", project_slug, filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        return f"Successfully updated {filepath}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

@tool
@task(name="fetch_url")
def fetch_url(url: str) -> str:
    """Fetch and return the text content of a webpage. Useful for reading articles or documentation found during a search."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        return soup.get_text(separator="\n", strip=True)
    except Exception as e:
        return f"Error fetching URL {url}: {str(e)}"

@tool
@task(name="list_project_files")
def list_project_files(project_slug: str) -> str:
    """List all files and directories in a specific project's output folder.
    Use this to understand the current structure of a generated project.
    """
    project_dir = os.path.join("output", project_slug)
    if not os.path.exists(project_dir):
        return f"Project {project_slug} not found."
        
    tree = []
    for root, dirs, files in os.walk(project_dir):
        level = root.replace(project_dir, '').count(os.sep)
        indent = ' ' * 4 * (level)
        tree.append(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            tree.append(f"{subindent}{f}")
    return "\n".join(tree)

@tool
@task(name="create_project_file")
def create_project_file(project_slug: str, filename: str, content: str) -> str:
    """Create a new file in a generated project's output directory.
    Use this when adding an entirely new script, config, or module to a project.
    """
    filepath = os.path.join("output", project_slug, filename)
    if os.path.exists(filepath):
        return f"File {filepath} already exists. Use edit_project_file to modify it."
        
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully created {filepath}"
    except Exception as e:
        return f"Error creating file: {str(e)}"

@tool
@task(name="execute_python_code")
def execute_python_code(code: str) -> str:
    """Execute a python script in a sandboxed subprocess and return its stdout and stderr.
    Use this to run engineering calculations, test APIs, or verify data logic.
    """
    try:
        result = subprocess.run(
            ["python", "-c", code],
            capture_output=True,
            text=True,
            timeout=15
        )
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        return output if output.strip() else "Script executed successfully with no output."
    except subprocess.TimeoutExpired:
        return "Error: Script execution timed out after 15 seconds."
    except Exception as e:
        return f"Error executing python code: {str(e)}"
