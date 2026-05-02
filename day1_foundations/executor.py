"""
Day 1 — Step 4: registry + dispatcher.

Tiny but critical. Three ideas:
  1. REGISTRY — string name → function. The bridge between the LLM's world
     (it emits names) and your code's world (you call callables).
  2. DEFENSIVE — always check the name exists. The LLM can hallucinate
     tool names.
  3. ALWAYS try/except — return errors as strings. The LLM treats them as
     observations and can recover, instead of crashing the agent loop.
"""

from tools import calculate, get_current_time, search_web

TOOL_REGISTRY = {
    "get_current_time": get_current_time,
    "search_web": search_web,
    "calculate": calculate,
}


def execute_tool(name: str, args: dict) -> str:
    """Look the tool up by name, run it with **args, return a string result."""
    if name not in TOOL_REGISTRY:
        return f"Error: unknown tool '{name}'. Available: {list(TOOL_REGISTRY)}"
    try:
        return str(TOOL_REGISTRY[name](**args))
    except TypeError as exc:
        return f"Error: bad arguments for '{name}': {exc}"
    except Exception as exc:  # pragma: no cover - error surfaced to LLM
        return f"Error running '{name}': {exc}"
