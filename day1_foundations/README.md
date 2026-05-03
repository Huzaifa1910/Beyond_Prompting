# Day 1 — Single-Agent Research Assistant

This folder is **Project #1** from the bootcamp. It mirrors slides 13–22 of `slides/Beyond_Prompting.pptx`.

By the end of Day 1 you will have built — across 7 explicit steps — an autonomous agent in roughly 80 lines of Python: an LLM reasoning core, three plain-Python tools, JSON schemas, a tool dispatcher, working memory, and a ReAct loop. The `main.py` then turns it into a runnable research assistant.

---

## File map → slide step

| Slide | Step | File | What it adds |
|---|---|---|---|
| 13 | 1 | `agent.py` (`ask_llm`) | Single LLM call. *Not yet agentic.* |
| 14 | 2 | `tools.py` | Plain Python functions — `get_current_time`, `search_web`, `calculate`. |
| 15 | 3 | `schemas.py` | JSON tool descriptions — the contract the LLM reads. |
| 16 | 4 | `executor.py` | `TOOL_REGISTRY` + `execute_tool()` with try/except. |
| 17 | 5 | `memory.py` | `AgentMemory` class wrapping the messages list. |
| 18 | 6 | `agent.py` (`run_agent`) | The ReAct loop. **The heart of the agent.** |
| 20 | 7 | `main.py` | Project #1 entry point. |

The numbered legacy scripts (`01_…08_…`) live in `_legacy_scripts/` for reference; the canonical Day 1 flow is the six files above.

---

## Run it

From the repo root:

```bash
# 1. Install (Python 3.11+)
python3.11 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. API key
cp .env.example .env
# open .env and paste your OPENAI_API_KEY

# 3. Run Project #1
cd day1_foundations
python main.py
```

The default goal is the slide-canonical *"Research the 3 biggest trends in Agentic AI this year…"*. You can override it by passing your own:

```bash
python main.py "How many seconds in a fortnight, and search for context on MCP."
```

You should see the agent's loop printed step-by-step — each `tool=… args=…` line is one trip through the ReAct cycle.

---

## Step-by-step facilitator script

These notes are deliberately short — the slide notes have the full talk track. Use this as the on-laptop walkthrough.

### Step 1 — Reasoning core (`agent.py` → `ask_llm`)

Open `agent.py`. Highlight three lines: client construction, `messages=[…]`, `response.choices[0].message.content`. Run it (`python agent.py`). The model answers a question in one shot. **Tag it on screen: "this is GenAI, not yet agentic."**

### Step 2 — Tools as plain functions (`tools.py`)

Open `tools.py`. Three rules: simple inputs, string outputs, side effects guarded. Demonstrate by importing in a REPL: `from tools import calculate; calculate("2+3*4")`.

### Step 3 — Tool schemas (`schemas.py`)

Open `schemas.py`. Emphasise: **the schema is the contract**. The LLM never reads your Python. The `description` field is free prompt engineering — write it like a docstring.

### Step 4 — Executor (`executor.py`)

Two ideas: a registry mapping name → function, and a defensive `execute_tool()` that converts every error into a string the LLM can read. Demonstrate the failure mode: `execute_tool("nope", {})`.

### Step 5 — Memory (`memory.py`)

Walk the four roles: `system`, `user`, `assistant`, `tool`. Show how `add_assistant` preserves `tool_calls` so the next turn can attach `tool` results to the right `tool_call_id`.

### Step 6 — ReAct loop (`agent.py` → `run_agent`)

This is **the** slide of the morning. Walk line-by-line:
1. Init memory with system prompt + user goal.
2. Loop up to `max_steps` (safety net).
3. Call the LLM with the full message history + the tool schemas.
4. Append the response.
5. **No `tool_calls`?** — the model is done. Return its content.
6. **Has `tool_calls`?** — run each, append the result, loop.

Run `python main.py`. Watch the agent take multiple steps before it answers.

### Step 7 — Project #1 (`main.py`)

Show that `main.py` is *trivial* — the agent does all the work. Celebrate: every characteristic from slide 8 is now in the code.

---

## `search_web` — live DuckDuckGo search

`search_web` uses the [`ddgs`](https://pypi.org/project/ddgs/) package (formerly `duckduckgo-search`) to do real web search with no API key. Install once with `pip install ddgs` (already in `requirements.txt`). The function returns a compact bullet list of *title / snippet / url* lines so the agent can quote sources back in its answer.

**No package installed?** It falls back to a tiny hard-coded dataset for three workshop-friendly queries (Agentic AI trends, multi-agent 2026, MCP) so the script still runs offline. The hint in the response tells the user how to enable live search.

**Want to swap providers?** Replace the `DDGS().text(...)` call with Tavily / Serper / Brave Search and return the same string format — the agent doesn't care where the string came from.

---

## Common gotchas

- **`OPENAI_API_KEY not set`** — re-check `.env` exists and `python-dotenv` is installed.
- **`max_steps` exhausted** — the model is looping. Tighten the system prompt or check tool error messages.
- **Tool-call name mismatch** — the LLM emitted a name not in `TOOL_REGISTRY`. Confirm `schemas.py` and `executor.py` agree on every name string.
- **`Error searching '...'` in tool results** — DuckDuckGo throttled the request. Wait 30 seconds and retry, or reduce `max_results` in `tools.py`.
