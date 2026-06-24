import os
import sys
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

from netra import Netra
from netra.instrumentation.instruments import InstrumentSet

Netra.init(
    app_name="conversational-project-agent",
    environment="production",
    headers=f"x-api-key={os.getenv('NETRA_API_KEY')}" if os.getenv("NETRA_API_KEY") else None,
    trace_content=True,
    instruments={InstrumentSet.OPENAI, InstrumentSet.LANGCHAIN},
)

import json
import uuid
import asyncio
from typing import List, Optional
from pydantic import BaseModel
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from chatbot import build_chatbot_graph

app = FastAPI(title="Conversational Project Agent")

app.mount("/output", StaticFiles(directory="output"), name="output")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CHATS_FILE = "chats.json"

def load_chats():
    if os.path.exists(CHATS_FILE):
        with open(CHATS_FILE, "r") as f:
            return json.load(f)
    return []

def save_chats(chats):
    with open(CHATS_FILE, "w") as f:
        json.dump(chats, f)

MEMORIES_FILE = "memories.json"

def load_memories():
    if os.path.exists(MEMORIES_FILE):
        with open(MEMORIES_FILE, "r") as f:
            return json.load(f)
    return []

def save_memories(memories):
    with open(MEMORIES_FILE, "w") as f:
        json.dump(memories, f)

class CreateChatRequest(BaseModel):
    title: str

class SendMessageRequest(BaseModel):
    message: str

class CreateMemoryRequest(BaseModel):
    content: str



@app.get("/api/chats")
async def get_chats():
    return load_chats()

@app.post("/api/chats")
async def create_chat(req: CreateChatRequest):
    chats = load_chats()
    new_chat = {
        "id": str(uuid.uuid4()),
        "title": req.title
    }
    chats.append(new_chat)
    save_chats(chats)
    return new_chat

@app.delete("/api/chats/{thread_id}")
async def delete_chat(thread_id: str):
    chats = load_chats()
    filtered_chats = [c for c in chats if c["id"] != thread_id]
    if len(filtered_chats) == len(chats):
        raise HTTPException(status_code=404, detail="Chat not found")
    save_chats(filtered_chats)
    
    # We could also delete from SQLite here, but for now just removing from UI is fine
    return {"status": "deleted"}

@app.get("/api/memories")
async def get_memories():
    return load_memories()

@app.post("/api/memories")
async def create_memory(req: CreateMemoryRequest):
    memories = load_memories()
    new_memory = {
        "id": str(uuid.uuid4()),
        "content": req.content
    }
    memories.append(new_memory)
    save_memories(memories)
    return new_memory

@app.delete("/api/memories/{memory_id}")
async def delete_memory(memory_id: str):
    memories = load_memories()
    filtered_memories = [m for m in memories if m["id"] != memory_id]
    if len(filtered_memories) == len(memories):
        raise HTTPException(status_code=404, detail="Memory not found")
    save_memories(filtered_memories)
    return {"status": "deleted"}

@app.get("/api/projects")
async def get_projects():
    if not os.path.exists("output"):
        return []
    
    projects = []
    for slug in os.listdir("output"):
        pdir = os.path.join("output", slug)
        if os.path.isdir(pdir):
            files = []
            for f in os.listdir(pdir):
                if os.path.isfile(os.path.join(pdir, f)):
                    files.append(f)
                elif os.path.isdir(os.path.join(pdir, f)) and f == "code":
                    for cf in os.listdir(os.path.join(pdir, f)):
                        files.append(f"code/{cf}")
            projects.append({"slug": slug, "files": files})
    return projects

@app.get("/api/chats/{thread_id}/history")
async def get_chat_history(thread_id: str):
    # This endpoint could reconstruct history from the checkpointer
    # For simplicity, our frontend can just keep its own local state when opened,
    # or we can read from the checkpointer.
    async with AsyncSqliteSaver.from_conn_string("memory.db") as checkpointer:
        graph = build_chatbot_graph().compile(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": thread_id}}
        state = await graph.aget_state(config)
        if not state or "messages" not in state.values:
            return []
            
        history = []
        for msg in state.values["messages"]:
            if isinstance(msg, SystemMessage):
                continue
            history.append({
                "role": "user" if isinstance(msg, HumanMessage) else "agent",
                "content": msg.content
            })
        return history

from netra.decorators import workflow

@app.post("/api/chats/{thread_id}/message")
async def send_message(thread_id: str, req: SendMessageRequest):
    @workflow(name="chat-message")
    async def generate():
        async with AsyncSqliteSaver.from_conn_string("memory.db") as checkpointer:
            graph = build_chatbot_graph().compile(checkpointer=checkpointer)
            config = {"configurable": {"thread_id": thread_id}}
            
            inputs = {"messages": [HumanMessage(content=req.message)]}
            try:
                async for event in graph.astream_events(inputs, config, version="v2"):
                    kind = event["event"]
                    if kind == "on_chat_model_stream":
                        chunk = event["data"]["chunk"]
                        if chunk.content:
                            yield f"data: {json.dumps({'type': 'token', 'content': chunk.content})}\n\n"
                    elif kind == "on_tool_start":
                        tool_name = event.get("name", "unknown")
                        yield f"data: {json.dumps({'type': 'tool', 'content': f'Using tool: {tool_name}'})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
                
                yield "data: [DONE]\n\n"
            
    return StreamingResponse(generate(), media_type="text/event-stream")



if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
