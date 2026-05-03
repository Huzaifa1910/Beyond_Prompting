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


def search_web(query: str, max_results: int = 5) -> str:
    """
    Live web search via DuckDuckGo (no API key required).

    Uses the `ddgs` package (formerly `duckduckgo-search`). Falls back to a tiny
    canned dataset when the package isn't installed so the workshop still runs
    offline.

    The LLM reads the return value as one big string of text — that's why we
    format it as a bullet list of `title / snippet / url` lines.
    """
    DDGS = None
    try:
        from ddgs import DDGS  # current package name (>= 8.x)
    except ImportError:
        try:
            from duckduckgo_search import DDGS  # legacy name (<= 7.x)
        except ImportError:
            return _canned_search(query)

    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query,
                    region="wt-wt",        # global, no geographic bias
                    safesearch="moderate",
                    max_results=max_results,
                )
            )
    except Exception as exc:  # pragma: no cover — network/throttle errors
        return f"Error searching '{query}': {exc}"

    if not results:
        return f"No results for {query!r}. Try rewording the query."

    lines = [f"Top {len(results)} results for {query!r}:"]
    for r in results:
        title = (r.get("title") or "").strip()
        snippet = (r.get("body") or "").strip()
        url = (r.get("href") or "").strip()
        if len(snippet) > 220:
            snippet = snippet[:220].rstrip() + "…"
        lines.append(f"• {title}" if title else "• (no title)")
        if snippet:
            lines.append(f"  {snippet}")
        if url:
            lines.append(f"  → {url}")
    return "\n".join(lines)


def _canned_search(query: str) -> str:
    """Offline fallback used only when the ddgs package isn't installed."""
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
            "MCP (Model Context Protocol) is an open standard from Anthropic: "
            "one server, any client. Claude Desktop, Cursor, custom agents — "
            "all plug in without bespoke integrations."
        ),
    }
    key = query.lower().strip()
    for k, v in canned.items():
        if k in key:
            return f"[offline canned] Top results for '{query}': {v}"
    return (
        f"[offline] No canned match for '{query}'. "
        "Install ddgs (`pip install ddgs`) for live web search."
    )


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