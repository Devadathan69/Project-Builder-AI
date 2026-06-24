from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import ToolNode, tools_condition
from netra.decorators import agent, task

import os
import json
from tools import (
    web_search, reddit_search, market_analysis, generate_engineering_spec, save_memory,
    github_search, read_project_file, edit_project_file, delete_memory,
    fetch_url, list_project_files, create_project_file, execute_python_code
)

class ChatbotState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@agent(name="chatbot-agent")
def chatbot_node(state: ChatbotState):
    messages = state["messages"]
    # Add system prompt if not present
    if not messages or not isinstance(messages[0], SystemMessage):
        # Load memories if any
        memories_text = ""
        if os.path.exists("memories.json"):
            with open("memories.json", "r") as f:
                memories = json.load(f)
                if memories:
                    memories_list = [m["content"] for m in memories]
                    memories_text = "\n\nUser Memories/Preferences:\n" + "\n".join(f"- {m}" for m in memories_list)

        # Fetch system prompt from Netra Prompt Studio
        from netra import Netra
        prompt_data = Netra.prompts.get_prompt(name="Project Builder Agent")
        
        if isinstance(prompt_data, dict) and prompt_data.get("template"):
            base_prompt = prompt_data["template"]
        elif hasattr(prompt_data, "template") and prompt_data.template:
            base_prompt = prompt_data.template
        elif isinstance(prompt_data, str) and prompt_data.strip():
            base_prompt = prompt_data
        else:
            base_prompt = ""

        sys_msg = SystemMessage(
            content=f"{base_prompt}{memories_text}"
        )
        messages = [sys_msg] + list(messages)

    llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
    llm_with_tools = llm.bind_tools([
        web_search, reddit_search, market_analysis, generate_engineering_spec, save_memory,
        github_search, read_project_file, edit_project_file, delete_memory,
        fetch_url, list_project_files, create_project_file, execute_python_code
    ])
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def build_chatbot_graph() -> StateGraph:
    """Builds a conversational chatbot graph that can use tools."""
    tools = [
        web_search, reddit_search, market_analysis, generate_engineering_spec, save_memory,
        github_search, read_project_file, edit_project_file, delete_memory,
        fetch_url, list_project_files, create_project_file, execute_python_code
    ]

    builder = StateGraph(ChatbotState)

    builder.add_node("chatbot", chatbot_node)

    tool_node = ToolNode(tools=tools)

    @task(name="tools_execution")
    def tools_node(state: ChatbotState):
        return tool_node.invoke(state)

    builder.add_node("tools", tools_node)

    builder.add_edge(START, "chatbot")
    builder.add_conditional_edges(
        "chatbot",
        tools_condition,
        {"tools": "tools", END: END}
    )
    builder.add_edge("tools", "chatbot")

    return builder
