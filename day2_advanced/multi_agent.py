"""
Day 2 — Project #2: Multi-Agent Research System.

Three specialised agents that hand off through a shared TypedDict state,
glued together by LangGraph, with a Human-in-the-Loop checkpoint before
the Writer node.

  Strategist  →  Researcher  →  [HITL pause]  →  Writer

This is the file the slides reference as `multi_agent.py`. Steps 8, 9, 10.

Run from the day2_advanced/ directory:
    python multi_agent.py
or pass your own topic:
    python multi_agent.py "the state of MCP adoption in 2026"
"""

from __future__ import annotations

import os
import sys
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

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
llm = ChatOpenAI(model=MODEL, temperature=0)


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
    response = llm.invoke([
        SystemMessage(content=STRATEGIST_SYSTEM),
        HumanMessage(content=state["topic"]),
    ])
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
        answer = run_agent(question, max_steps=5, verbose=False)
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
    response = llm.invoke([
        SystemMessage(content=WRITER_SYSTEM),
        HumanMessage(content=f"Topic: {state['topic']}\n\nFindings:\n{findings_block}"),
    ])
    print("\n[writer] brief drafted.")
    return {"brief": response.content}


# ---------------------------------------------------------------------------
# STEP 10 — Wire the graph + Human-in-the-Loop.
# ---------------------------------------------------------------------------
def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("strategist", strategist_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)

    graph.set_entry_point("strategist")
    graph.add_edge("strategist", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)

    # interrupt_before=["writer"] is the HITL magic: execution PAUSES so a
    # human can review the plan + findings before the Writer drafts the brief.
    return graph.compile(checkpointer=MemorySaver(), interrupt_before=["writer"])


def main() -> None:
    topic = " ".join(sys.argv[1:]) or "the state of multi-agent AI orchestration in 2026"
    app = build_graph()
    config = {"configurable": {"thread_id": "session-1"}}

    print(f"\n=== Project #2 — Multi-Agent Research System ===")
    print(f"Topic: {topic}")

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
        return

    # 3) Resume from where we paused: the Writer node.
    for _ in app.stream(None, config=config):
        pass

    final = app.get_state(config).values
    print("\n=== Final brief ===")
    print(final["brief"])


if __name__ == "__main__":
    main()
