"""
Day 1 — Step 2: tools are just plain Python functions.

Three rules from the slide:
  1. Simple input types — strings, ints, floats. Nothing exotic.
  2. Return a string — the LLM reads tool output as text.
  3. Side effects are fine, but always guard them.
"""

from datetime import datetime


def get_current_time() -> str:
    """Return the current local time, ISO-formatted."""
    return datetime.now().isoformat(timespec="seconds")


def search_web(query: str) -> str:
    """
    Stand-in for a real search API.

    In production swap this for Tavily / Serper / Brave Search and return
    a short snippet (or join the top-K results). The agent only needs a
    string — it doesn't care where the string came from.
    """
    # Tiny canned dataset so the workshop runs without API keys.
    canned = {
        "agentic ai trends": (
            "Top trends: (1) multi-agent orchestration with LangGraph, "
            "(2) tool-calling reliability >95% with GPT-4o-mini, "
            "(3) open standards like MCP for tool reuse."
        ),
        "multi-agent 2026": (
            "Production multi-agent systems converged on: planner+worker+critic "
            "patterns, human-in-the-loop checkpoints, and shared TypedDict state."
        ),
        "model context protocol": (
            "MCP (Model Context Protocol) is an open standard from Anthropic: one "
            "server exposes tools that any MCP-compatible client (Claude Desktop, "
            "Cursor, custom agents) can plug into without bespoke integrations."
        ),
    }
    key = query.lower().strip()
    for k, v in canned.items():
        if k in key:
            return f"Top results for '{query}': {v}"
    return f"Top results for '{query}': (no canned match — wire up Tavily/Serper for live search)"


def calculate(expression: str) -> str:
    """
    Evaluate a basic arithmetic expression.

    Defensive: rejects anything that isn't digits/operators so we don't
    eval arbitrary Python.
    """
    allowed = set("0123456789+-*/().% ")
    if not expression or any(c not in allowed for c in expression):
        return "Error: only digits and + - * / ( ) . % are allowed."
    try:
        # eval is bounded by the allow-list above.
        return str(eval(expression, {"__builtins__": {}}, {}))  # noqa: S307
    except Exception as exc:  # pragma: no cover - error surfaced to LLM
        return f"Error: {exc}"
