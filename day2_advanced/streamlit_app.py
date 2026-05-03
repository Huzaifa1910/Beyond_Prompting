"""
Day 2 — Streamlit chat UI with conversation buffer memory.

Same agent + tools + memory as `api.py`, but with a Streamlit chat front-end
instead of a REST API. Built so attendees can see all of Day 2 working in one
window: tools, memory across turns, optional Langfuse tracing.

Run from the day2_advanced/ directory:
    streamlit run streamlit_app.py

Then open http://localhost:8501 in a browser.
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

# Reuse Day 1 tool implementations.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "day1_foundations"))
from tools import calculate as _calculate           # noqa: E402
from tools import get_current_time as _get_time     # noqa: E402
from tools import search_web as _search_web         # noqa: E402

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
SYSTEM_PROMPT = (
    "You are a helpful research assistant with memory across this conversation. "
    "Use the tools (search_web, calculate, get_current_time) whenever the answer "
    "depends on fresh information, math, or the current time. Cite the tool you "
    "used in your final answer when relevant."
)


# ---------------------------------------------------------------------------
# Tools — wrap Day 1 plain Python functions as LangChain @tool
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
# Optional Langfuse callback
# ---------------------------------------------------------------------------
LANGFUSE_ENABLED = bool(
    os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")
)
_lf_callbacks: list = []
if LANGFUSE_ENABLED:
    try:
        from langfuse.langchain import CallbackHandler
        _lf_callbacks = [CallbackHandler()]
    except ImportError:
        LANGFUSE_ENABLED = False


# ---------------------------------------------------------------------------
# Build the agent ONCE per Streamlit process and cache it.
# Memory lives in the checkpointer; we key per session_id below.
# ---------------------------------------------------------------------------
@st.cache_resource
def build_agent():
    llm = ChatOpenAI(model=MODEL, temperature=0)
    return create_react_agent(
        llm,
        tools=[search_web, calculate, get_current_time],
        checkpointer=MemorySaver(),
    )


def run_agent(user_message: str, session_id: str) -> dict[str, Any]:
    """Send one user turn, return the assistant reply + any tool calls made."""
    agent = build_agent()
    config: dict[str, Any] = {"configurable": {"thread_id": session_id}}
    if _lf_callbacks:
        config["callbacks"] = _lf_callbacks

    # Inject the system prompt only on the first turn of this session.
    state = agent.get_state(config)
    has_history = bool(state.values.get("messages"))
    new_msgs: list[Any] = []
    if not has_history:
        new_msgs.append(SystemMessage(content=SYSTEM_PROMPT))
    new_msgs.append(HumanMessage(content=user_message))

    result = agent.invoke({"messages": new_msgs}, config=config)
    final = result["messages"][-1]
    answer = final.content if isinstance(final.content, str) else str(final.content)

    # Pull all tool calls + tool results from this turn for display.
    tool_uses: list[dict[str, Any]] = []
    for m in result["messages"]:
        if isinstance(m, AIMessage) and getattr(m, "tool_calls", None):
            for tc in m.tool_calls:
                tool_uses.append({"name": tc.get("name", ""), "args": tc.get("args", {}), "id": tc.get("id")})
        if isinstance(m, ToolMessage):
            for tu in tool_uses:
                if tu.get("id") == getattr(m, "tool_call_id", None):
                    tu["result"] = (m.content if isinstance(m.content, str) else str(m.content))[:400]

    return {
        "answer": answer,
        "tool_uses": tool_uses,
        "message_count": len(result["messages"]),
    }


def reset_session(session_id: str) -> None:
    """Wipe the LangGraph buffer for this session so the next turn starts fresh."""
    storage = getattr(build_agent().checkpointer, "storage", None)
    if storage is None:
        return
    for k in list(storage.keys()):
        if k == session_id or (isinstance(k, tuple) and session_id in k):
            del storage[k]


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Beyond Prompting — Day 2 Chat",
    page_icon="🤖",
    layout="centered",
)

# Init per-browser session state
if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex[:8]
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- SIDEBAR ----------
with st.sidebar:
    st.title("Beyond Prompting")
    st.caption("Day 2 — Chat with Memory")
    st.divider()

    st.text_input(
        "Session ID",
        key="session_id",
        help="Same ID = same conversation memory. Change it to start a fresh thread.",
    )

    st.caption(f"**Model:** `{MODEL}`")
    st.caption("**Memory:** ConversationBufferMemory (LangGraph `MemorySaver`)")
    st.caption("**Tools:** `search_web` · `calculate` · `get_current_time`")

    if LANGFUSE_ENABLED:
        host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        st.success(f"🟢 Langfuse → {host}")
    else:
        st.info("Langfuse off (set LANGFUSE_* env vars to enable)")

    st.divider()

    if st.button("🧹  Clear conversation", use_container_width=True):
        reset_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

    if st.button("🔄  New session ID", use_container_width=True):
        st.session_state.session_id = uuid.uuid4().hex[:8]
        st.session_state.messages = []
        st.rerun()

    st.caption(f"Turns this session: **{len(st.session_state.messages) // 2}**")

# ---------- MAIN CHAT ----------
st.title("Day 2 — Chat with Memory")
st.caption(
    "Send a message. Then send another. The agent will remember names, prior "
    "answers, anything you told it earlier — that's conversation buffer memory."
)

# Replay history on rerun
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        for tu in msg.get("tool_uses", []):
            with st.expander(f"🔧  {tu['name']}({', '.join(f'{k}={v!r}' for k, v in tu['args'].items())})"):
                if "result" in tu:
                    st.code(tu["result"], language="text")
                else:
                    st.caption("(no recorded result)")

# New input
if prompt := st.chat_input("Ask anything…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                result = run_agent(prompt, st.session_state.session_id)
            except Exception as exc:
                st.error(f"Agent error: {exc}")
                st.stop()

        st.markdown(result["answer"])
        for tu in result["tool_uses"]:
            args_str = ", ".join(f"{k}={v!r}" for k, v in tu["args"].items())
            with st.expander(f"🔧  {tu['name']}({args_str})"):
                if "result" in tu:
                    st.code(tu["result"], language="text")
                else:
                    st.caption("(no recorded result)")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "tool_uses": result["tool_uses"],
        }
    )
