"""
Day 2 — Project #2: Multi-Agent Research System.

Three specialised agents that hand off through a shared TypedDict state,
glued together by LangGraph, with a Human-in-the-Loop checkpoint before
the Writer node.

  Strategist  →  Researcher  →  [HITL pause]  →  Writer

This is the file the slides reference as `multi_agent.py`. Steps 8, 9, 10.

Observability — OPTIONAL.
  If LANGFUSE_PUBLIC_KEY + LANGFUSE_SECRET_KEY (and LANGFUSE_HOST for self-host)
  are set in your .env, every LangChain LLM call inside this graph is traced to
  your Langfuse instance, and each Researcher sub-question gets its own span.
  Open http://localhost:3000 (default self-host) to see the traces. With no env
  vars set, Langfuse is silently bypassed and the script behaves exactly as
  before.

Run from the day2_advanced/ directory:
    python multi_agent.py
or pass your own topic:
    python multi_agent.py "the state of MCP adoption in 2026"
"""

from __future__ import annotations

import email
import os
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

# Reuse the Day-1 single-agent. The Researcher node IS our Day-1 agent.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "day1_foundations"))
from agent import run_agent  # noqa: E402

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1")
llm = ChatOpenAI(model=MODEL, temperature=0)


# ---------------------------------------------------------------------------
# OBSERVABILITY — Langfuse (optional, opt-in via env vars)
# ---------------------------------------------------------------------------
# We try to import langfuse and configure it. If the package isn't installed
# OR the keys aren't set, we fall back to no-op shims so the rest of the file
# doesn't have to care.
LANGFUSE_ENABLED = bool(
    os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")
)

_lf = None
_lf_callbacks: list = []
_span_factory = None  # picked at init time so we work with langfuse v3 OR v4
if LANGFUSE_ENABLED:
    try:
        from langfuse import get_client
        from langfuse.langchain import CallbackHandler

        _lf = get_client()           # reads LANGFUSE_* env vars
        _lf_callbacks = [CallbackHandler()]
        host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        print(f"[langfuse] tracing enabled → {host}")

        # Pick the right span API for this langfuse version.
        if hasattr(_lf, "start_as_current_observation"):
            # v4+ — observations have a typed kind ("span" / "generation" / "event").
            def _span_factory(name, **input_kwargs):
                return _lf.start_as_current_observation(
                    name=name, as_type="span", input=input_kwargs
                )
        elif hasattr(_lf, "start_as_current_span"):
            # v3
            def _span_factory(name, **input_kwargs):
                return _lf.start_as_current_span(name=name, input=input_kwargs)
    except ImportError:
        print(
            "[langfuse] langfuse package not installed; tracing skipped. "
            "Run `pip install langfuse` to enable."
        )


def _trace_config(thread_id: str = "session-1") -> dict:
    """LangGraph/LangChain config dict, with Langfuse callbacks attached when on."""
    config: dict = {"configurable": {"thread_id": thread_id}}
    if _lf_callbacks:
        config["callbacks"] = _lf_callbacks
    return config


@contextmanager
def _span(name: str, **input_kwargs):
    """Wrap a block in a Langfuse span. No-ops when tracing is off."""
    if _span_factory is None:
        yield None
        return
    with _span_factory(name, **input_kwargs) as span:
        yield span


# ---------------------------------------------------------------------------
# STEP 8 — The shared blackboard.
# ---------------------------------------------------------------------------
class ResearchState(TypedDict):
    topic: str
    plan: list[str]      # filled by Strategist
    findings: list[str]  # filled by Researcher
    brief: str           # filled by Writer


# ---------------------------------------------------------------------------
# STEP 9 — Each agent is a function that reads + writes state.
# ---------------------------------------------------------------------------
STRATEGIST_SYSTEM = (
    "You are a Research Strategist. "
    "Given a topic, break it into 3 to 5 focused, non-overlapping sub-questions. "
    "Return ONE sub-question per line. No numbering, no bullets, no commentary."
)


def strategist_node(state: ResearchState) -> dict:
    """Decompose the topic into sub-questions. No tools — pure planning."""
    response = llm.invoke(
        [
            SystemMessage(content=STRATEGIST_SYSTEM),
            HumanMessage(content=state["topic"]),
        ],
        config=_trace_config(),
    )
    questions = [q.strip(" -•\t") for q in response.content.splitlines() if q.strip()]
    questions = [q for q in questions if len(q) > 5][:5]
    print(f"\n[strategist] {len(questions)} sub-question(s) planned:")
    for q in questions:
        print(f"  • {q}")
    return {"plan": questions}


def researcher_node(state: ResearchState) -> dict:
    """For each sub-question, run the Day-1 agent and collect its answer."""
    findings: list[str] = []
    for i, question in enumerate(state["plan"], 1):
        print(f"\n[researcher] {i}/{len(state['plan'])}  {question}")
        # Each sub-question gets its own Langfuse span (when tracing is on).
        with _span(f"researcher.q{i}", question=question) as span:
            answer = run_agent(question, max_steps=5, verbose=False)
            if span is not None:
                span.update(output={"answer": answer})
        findings.append(f"Q: {question}\nA: {answer}")
    return {"findings": findings}


WRITER_SYSTEM = (
    "You are a Technical Writer. "
    "Synthesise the supplied research findings into a concise, well-structured brief: "
    "an executive-summary paragraph followed by bullet-point sections. "
    "Do not invent facts beyond the findings. Cite which sub-question each insight comes from."
)


def writer_node(state: ResearchState) -> dict:
    """Synthesise findings into a final brief."""
    findings_block = "\n\n".join(state["findings"])
    response = llm.invoke(
        [
            SystemMessage(content=WRITER_SYSTEM),
            HumanMessage(content=f"Topic: {state['topic']}\n\nFindings:\n{findings_block}"),
        ],
        config=_trace_config(),
    )
    print("\n[writer] brief drafted.")
    return {"brief": response.content}

# use gmail smtp and send the write briefing to the user email address
def email_briefing(state: ResearchState) -> dict:
    """Send the briefing to the user's email address."""
    import smtplib
    from email.mime.text import MIMEText

    # Create the email message
    msg = MIMEText(state["brief"])
    msg['Subject'] = 'Your Research Briefing'
    msg['From'] = 'huzaifaghori000@gmail.com'
    msg['To'] = 'huzaifaghori000@gmail.com'
    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls()
        server.login('huzaifaghori000@gmail.com', 'app password')
        server.send_message(msg)
    print(f"\n[emailer] briefing sent")


# ---------------------------------------------------------------------------
# STEP 10 — Wire the graph + Human-in-the-Loop.
# ---------------------------------------------------------------------------
def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("strategist", strategist_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)
    graph.add_node("emailer", email_briefing)

    graph.set_entry_point("strategist")
    graph.add_edge("strategist", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "emailer")

    graph.add_edge("emailer", END)  # END is a special terminal state that halts execution

    # interrupt_before=["writer"] is the HITL magic: execution PAUSES so a
    # human can review the plan + findings before the Writer drafts the brief.
    return graph.compile(checkpointer=MemorySaver(), interrupt_before=["writer"])


def main() -> None:
    topic = " ".join(sys.argv[1:]) or "the state of multi-agent AI orchestration in 2026"
    app = build_graph()
    app.get_graph().draw_png("graph.png")
    config = _trace_config()

    print(f"\n=== Project #2 — Multi-Agent Research System ===")
    print(f"Topic: {topic}")

    # Wrap the whole run in one outer span so the Langfuse trace shows a clean
    # parent timeline: Strategist → Researcher (with sub-spans) → HITL → Writer.
    with _span("multi_agent.run", topic=topic) as outer_span:
        # 1) Run until the HITL checkpoint.
        initial: ResearchState = {"topic": topic, "plan": [], "findings": [], "brief": ""}
        for _ in app.stream(initial, config=config):
            pass

        # 2) Show the human what's been gathered, and let them approve.
        snapshot = app.get_state(config).values
        print("\n--- HITL checkpoint ---")
        print(f"Plan ({len(snapshot['plan'])} sub-questions):")
        for q in snapshot["plan"]:
            print(f"  • {q}")
        print(f"\nFindings collected: {len(snapshot['findings'])}")

        answer = input("\nApprove and let the Writer draft the brief? [Y/n] ").strip().lower()
        if answer in {"n", "no"}:
            print("Cancelled before writer step. Findings remain in state for inspection.")
            if outer_span is not None:
                outer_span.update(output={"status": "cancelled-before-writer"})
            if _lf is not None:
                _lf.flush()
            return

        # 3) Resume from where we paused: the Writer node.
        for _ in app.stream(None, config=config):
            pass

        final = app.get_state(config).values
        print("\n=== Final brief ===")
        print(final["brief"])

        if outer_span is not None:
            outer_span.update(output={"brief_chars": len(final["brief"])})

    # Make sure all traces are flushed to Langfuse before the script exits.
    if _lf is not None:
        _lf.flush()


if __name__ == "__main__":
    main()


# - multi agent approach 
## agent1, Aggent2, Agent3, each with their own speciality
## shared state (blackboard) — TypedDict

# - agent supervisor
## AgentX --> Agent Y
## ------ --> Agent Z

# - Agent teams
## Super Agent

## AgentX --> Agent 1
## ------ --> Agent 2

## AgentY --> Agent 11
## ------ --> Agent 12

## AgentZ --> Agent 111
## ------ --> Agent 123


# Max retries 3


# Functions -- Code Reusability 

# in Langfuse we have to add same code snippet multiple times in each node