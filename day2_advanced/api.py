"""
Day 2 — FastAPI chat service with per-session conversation buffer memory.

Demonstrates two of the day's biggest ideas in one HTTP endpoint:
  1. An LLM agent that uses tools (the Day 1 tools — search_web, calculate, time).
  2. CONVERSATION-BUFFER MEMORY: every prior turn for a `session_id` is replayed
     to the model on the next call, so it remembers names, preferences, prior
     answers — anything you said earlier in the conversation.

Run from the day2_advanced/ directory:
    uvicorn api:app --reload

Then in Postman / curl:

    POST http://localhost:8000/chat
    { "session_id": "alice", "message": "My name is Alice. What's 17 * 23?" }

    POST http://localhost:8000/chat
    { "session_id": "alice", "message": "What's my name? And what was that math result?" }

The second call returns "Alice" + 391 — proof memory works.

Optional Langfuse tracing: set LANGFUSE_PUBLIC_KEY/SECRET_KEY/HOST in .env and
every call is traced to your Langfuse instance with one span per request.
"""

from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

# Reuse Day 1 tool implementations.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "day1_foundations"))
from tools import calculate as _calculate           # noqa: E402
from tools import get_current_time as _get_time     # noqa: E402
from tools import search_web as _search_web         # noqa: E402

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


# ---------------------------------------------------------------------------
# OBSERVABILITY (optional Langfuse callback) — same pattern as multi_agent.py
# ---------------------------------------------------------------------------
LANGFUSE_ENABLED = bool(
    os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")
)
_lf_callbacks: list = []
if LANGFUSE_ENABLED:
    try:
        from langfuse.langchain import CallbackHandler

        _lf_callbacks = [CallbackHandler()]
        host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        print(f"[langfuse] tracing enabled → {host}")
    except ImportError:
        print("[langfuse] langfuse not installed; tracing skipped.")


# ---------------------------------------------------------------------------
# TOOLS — wrap Day 1's plain Python functions as LangChain tools
# ---------------------------------------------------------------------------
@tool
def search_web(query: str) -> str:
    """Search the web for current information. Returns a short summary of top results."""
    return _search_web(query)


@tool
def calculate(expression: str) -> str:
    """Evaluate a basic arithmetic expression like '17 * 23' or '(120/8)*1.07'."""
    return _calculate(expression)


@tool
def get_current_time() -> str:
    """Return the current local time as an ISO-8601 string."""
    return _get_time()


# ---------------------------------------------------------------------------
# AGENT — single shared LangGraph ReAct agent with checkpointer.
#
# Why MemorySaver?
#   It implements LangGraph's checkpointer interface using an in-memory dict.
#   Per `thread_id` it stores the full message history — that is, conceptually,
#   exactly what `ConversationBufferMemory` does in classic LangChain. Every
#   subsequent call for the same thread_id replays the full prior history to
#   the model, which is the textbook definition of buffer memory.
#
#   Trade-off: state is lost on process restart. Swap MemorySaver →
#   SqliteSaver / RedisSaver for persistence across restarts.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a helpful research assistant. "
    "Plan, call tools when you need fresh information or math, and answer "
    "concisely. Cite the tool you used in your final answer when relevant. "
    "You have memory across messages in a conversation — remember and use "
    "anything the user has told you earlier."
)

llm = ChatOpenAI(model=MODEL, temperature=0)
checkpointer = MemorySaver()
agent = create_react_agent(
    llm,
    tools=[search_web, calculate, get_current_time],
    checkpointer=checkpointer,
)


# ---------------------------------------------------------------------------
# FASTAPI app + Pydantic schemas
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Beyond Prompting — Day 2 Chat API",
    description=(
        "FastAPI front door for the Day 2 single-agent ReAct loop with "
        "per-session conversation buffer memory. Built for Postman demos."
    ),
    version="1.0.0",
)


class ChatIn(BaseModel):
    message: str = Field(..., description="The user's next turn.")
    session_id: str = Field(
        "default",
        description="Stable ID for this conversation. Same ID = same memory.",
    )


class ChatOut(BaseModel):
    answer: str
    session_id: str
    message_count: int = Field(
        ..., description="Total messages now in this session's buffer."
    )


class HistoryEntry(BaseModel):
    role: str
    content: str
    name: str | None = None  # tool name when role == "tool"


class HistoryOut(BaseModel):
    session_id: str
    message_count: int
    messages: list[HistoryEntry]


class SessionInfo(BaseModel):
    session_id: str
    message_count: int


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _config(session_id: str) -> dict:
    cfg: dict[str, Any] = {"configurable": {"thread_id": session_id}}
    if _lf_callbacks:
        cfg["callbacks"] = _lf_callbacks
    return cfg


def _serialize_message(m) -> HistoryEntry:
    """Convert a LangChain message into a flat dict for the response."""
    if isinstance(m, SystemMessage):
        role = "system"
    elif isinstance(m, HumanMessage):
        role = "user"
    elif isinstance(m, AIMessage):
        role = "assistant"
    elif isinstance(m, ToolMessage):
        role = "tool"
    else:
        role = m.__class__.__name__.lower()
    content = m.content if isinstance(m.content, str) else str(m.content)
    name = getattr(m, "name", None)
    return HistoryEntry(role=role, content=content, name=name)


def _all_sessions() -> list[str]:
    """Snapshot of session IDs we've seen — works for MemorySaver only."""
    # MemorySaver stores checkpoints in a private dict keyed by thread_id.
    # We touch a private attribute on purpose — this is a tiny convenience
    # for the demo and would not exist in a production handler.
    storage = getattr(checkpointer, "storage", {})
    return sorted(storage.keys())


# ---------------------------------------------------------------------------
# ENDPOINTS
# ---------------------------------------------------------------------------
@app.get("/")
def root():
    return {
        "service": "Beyond Prompting — Day 2 Chat API",
        "model": MODEL,
        "memory": "ConversationBufferMemory (LangGraph MemorySaver per thread_id)",
        "tools": ["search_web", "calculate", "get_current_time"],
        "langfuse_enabled": LANGFUSE_ENABLED,
        "endpoints": {
            "POST /chat": "send a message; replies with memory of prior turns",
            "GET /sessions": "list every session_id seen this run",
            "GET /sessions/{session_id}": "full message buffer for one session",
            "DELETE /sessions/{session_id}": "clear that session's buffer",
        },
        "started_at": datetime.utcnow().isoformat() + "Z",
    }


@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn) -> ChatOut:
    """
    Send one user message. The agent uses tools as needed and replies. The full
    prior buffer for `session_id` is replayed automatically — the agent will
    remember anything you told it earlier.
    """
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Empty message.")

    # Inject the system prompt only on the first turn of a session.
    cfg = _config(payload.session_id)
    existing_state = agent.get_state(cfg)
    has_history = bool(existing_state.values.get("messages"))
    new_messages: list[Any] = []
    if not has_history:
        new_messages.append(SystemMessage(content=SYSTEM_PROMPT))
    new_messages.append(HumanMessage(content=payload.message))

    result = agent.invoke({"messages": new_messages}, config=cfg)
    final = result["messages"][-1]
    answer = final.content if isinstance(final.content, str) else str(final.content)

    return ChatOut(
        answer=answer,
        session_id=payload.session_id,
        message_count=len(result["messages"]),
    )


@app.get("/sessions", response_model=list[SessionInfo])
def list_sessions():
    out = []
    for sid in _all_sessions():
        try:
            state = agent.get_state({"configurable": {"thread_id": sid}})
            out.append(SessionInfo(session_id=sid, message_count=len(state.values.get("messages", []))))
        except Exception:
            continue
    return out


@app.get("/sessions/{session_id}", response_model=HistoryOut)
def get_history(session_id: str) -> HistoryOut:
    cfg = {"configurable": {"thread_id": session_id}}
    state = agent.get_state(cfg)
    msgs = state.values.get("messages", [])
    return HistoryOut(
        session_id=session_id,
        message_count=len(msgs),
        messages=[_serialize_message(m) for m in msgs],
    )


@app.delete("/sessions/{session_id}")
def delete_session(session_id: str):
    """Drop this session's memory. Next /chat call starts fresh."""
    storage = getattr(checkpointer, "storage", None)
    if storage is None:
        raise HTTPException(status_code=500, detail="Checkpointer storage unavailable.")
    removed = 0
    for k in list(storage.keys()):
        if k == session_id or (isinstance(k, tuple) and session_id in k):
            del storage[k]
            removed += 1
    return {"session_id": session_id, "checkpoints_removed": removed}


# Optional convenience: run with `python api.py` instead of uvicorn directly.
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
