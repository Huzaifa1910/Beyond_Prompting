# Day 2 — Multi-Agent Research System

This folder is **Project #2** from the bootcamp. It mirrors slides 28–32 of `slides/Beyond_Prompting.pptx`.

By the end of Day 2 you will have built three specialised agents that collaborate through a shared `TypedDict` state, glued together by LangGraph, with a Human-in-the-Loop checkpoint before the writer node drafts the final brief.

```
       Strategist  ──▶  Researcher  ──▶  [HITL pause]  ──▶  Writer  ──▶  END
       (no tools)       (reuses Day-1 run_agent)            (LLM only)
```

---

## File map → slide step

| Slide | Step | What it adds |
|---|---|---|
| 30 | 8 | `ResearchState` TypedDict — the shared blackboard. |
| 31 | 9 | Three node functions — `strategist_node`, `researcher_node`, `writer_node`. |
| 32 | 10 | `build_graph()` — `StateGraph`, edges, `interrupt_before=["writer"]` checkpoint. |

All three steps live in a single file: `multi_agent.py`.

---

## Run it

From the repo root:

```bash
source venv/bin/activate           # if not already
cd day2_advanced
python multi_agent.py
# or with your own topic:
python multi_agent.py "the state of MCP adoption in 2026"
```

What you should see:

1. The Strategist prints 3–5 sub-questions.
2. The Researcher loops over each, running the Day-1 `run_agent` per question. Watch the tool calls.
3. Execution **pauses** at the HITL checkpoint and asks for approval.
4. After you approve, the Writer drafts the final brief.

---

## Why this teaches multi-agent

- **Specialists beat generalists** (slide 24). Each node has ONE job and a SHORT system prompt.
- **Reuse is real** (slide 31). The Researcher *literally calls* the Day-1 agent. Day 2 stands on Day 1.
- **State is the contract** (slide 30). All three nodes read and write the same `TypedDict`. There is no other communication channel.
- **HITL is not optional in production** (slide 26). `interrupt_before=["writer"]` is one line; it gives a human the power to veto before the agent does anything irreversible.

---

## FastAPI service with conversation buffer memory (`api.py`)

A second deliverable for Day 2 sits in `api.py` — a small FastAPI app that exposes a `/chat` endpoint with **conversation buffer memory keyed by `session_id`**. Built for live demos in Postman.

### What memory means here

- The agent uses LangGraph's `MemorySaver` checkpointer scoped per `thread_id`.
- Conceptually identical to LangChain's classic `ConversationBufferMemory`: every prior message in this conversation is replayed to the model on the next call.
- **Same `session_id` → same memory.** Different `session_id` → fresh memory. Proves *per-user isolation* in one demo.

### Run it

```bash
cd day2_advanced
uvicorn api:app --reload
# server now at http://localhost:8000
# auto-generated Swagger UI at http://localhost:8000/docs
```

### Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET`    | `/`                                | Service info: model, tools, memory backend, Langfuse status. |
| `POST`   | `/chat`                            | Send `{session_id, message}` → agent replies, memory persists. |
| `GET`    | `/sessions`                        | List every `session_id` seen this run. |
| `GET`    | `/sessions/{session_id}`           | Full message buffer for that session. |
| `DELETE` | `/sessions/{session_id}`           | Wipe that session's buffer. |

### Demo flow (Postman)

A ready-to-import collection lives at `day2_advanced/postman_collection.json`. In Postman: **Import → choose file**, then run requests `00 → 08` in order. The script:

1. **Alice introduces herself** + asks math (`17 * 23`). Agent uses `calculate`, returns `391`.
2. **Alice memory check** (same `session_id`). Agent recalls name + the math result.
3. **Alice live search** — agent uses `search_web` (DuckDuckGo) and quotes real URLs.
4. **Bob asks "what's my name"** (different `session_id`). Agent should say it doesn't know — proves session isolation.
5. **List sessions / dump Alice's history / delete Alice / confirm reset.**

### Streamlit UI (`streamlit_app.py`)

Same agent + tools + memory as `api.py`, with a chat front-end instead of REST.

```bash
cd day2_advanced
streamlit run streamlit_app.py
# opens at http://localhost:8501
```

What it shows in one window:
- **Chat with memory** — same `session_id` keeps state across messages.
- **Visible tool calls** — each assistant turn that called a tool gets an expandable "🔧 search_web(query=…)" panel showing the actual call + result.
- **Sidebar controls** — change `session_id` to switch threads, "Clear conversation" to wipe the buffer, "New session ID" to start fresh.
- **Live Langfuse status** — green chip when tracing is on.

The chat UI and the FastAPI service are independent — run either one alone, or both at once. They use separate in-memory checkpointers, so a session in Streamlit isn't visible to `api.py` and vice-versa (intentional: keeps the demos isolated).

### Curl one-liners (if Postman isn't handy)

```bash
# turn 1
curl -s -X POST http://localhost:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"alice","message":"My name is Alice. What is 17 * 23?"}'

# turn 2 — memory test
curl -s -X POST http://localhost:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"alice","message":"What was my name, and that math result?"}'
```

### How memory plugs into the existing code

`api.py` reuses Day 1's `tools.py` (so the live DuckDuckGo `search_web` change is automatically wired in). It also respects the same `LANGFUSE_*` env vars as `multi_agent.py` — every `/chat` request gets a Langfuse trace if observability is enabled.

For production, swap `MemorySaver` for `SqliteSaver` or `RedisSaver` so memory survives restarts. The line to change is:

```python
checkpointer = MemorySaver()
# ↓ becomes
from langgraph.checkpoint.sqlite import SqliteSaver
checkpointer = SqliteSaver.from_conn_string("checkpoints.sqlite")
```

That's it — every endpoint keeps working, but state now persists.

---

## Observability with Langfuse (optional)

`multi_agent.py` is wired for [Langfuse](https://langfuse.com) tracing out of the box. When the env vars are present, every LangChain LLM call inside the graph is traced to your Langfuse instance, and each Researcher sub-question gets its own named span. With no env vars set, Langfuse is silently bypassed — the script behaves exactly the same.

### Self-host setup (assumes you already have Langfuse running)

```bash
# 1. Install the SDK
pip install langfuse>=3.0.0

# 2. Add three env vars to .env
echo "LANGFUSE_PUBLIC_KEY=pk-lf-..." >> .env
echo "LANGFUSE_SECRET_KEY=sk-lf-..." >> .env
echo "LANGFUSE_HOST=http://localhost:3000" >> .env  # default self-host base URL

# 3. Run as usual — first line of stdout will confirm tracing is on
python multi_agent.py
# >>> [langfuse] tracing enabled → http://localhost:3000
```

You'll get the public/secret keys from your Langfuse project settings (`Settings → API Keys → Create new keys`).

### What you'll see in the dashboard

One trace per workshop run with this structure:

```
multi_agent.run                     ← outer span
├── ChatOpenAI (Strategist)         ← auto-captured generation
├── researcher.q1
│   └── (Day-1 run_agent calls)     ← raw OpenAI not auto-traced; opaque work
├── researcher.q2
├── researcher.q3
└── ChatOpenAI (Writer)
```

The **Strategist** and **Writer** LLM calls show up as full *generations* (prompt, completion, tokens, latency, cost) because they go through LangChain. The **Researcher** sub-question spans show how long each sub-question takes — useful for spotting outliers — but the LLM calls *inside* `run_agent` are raw OpenAI SDK and don't get auto-instrumented. If you want generation-level detail there too, swap `from openai import OpenAI` → `from langfuse.openai import openai` in `day1_foundations/agent.py`.

### Why bother

For a teaching demo, Langfuse is the easiest "see what your agent did" tool. For real systems it's how you debug production incidents (replay any user's run), evaluate behaviour (annotate traces with scores), and watch costs (per-trace token totals). The point of the slide is that adding observability is ~6 lines of code, not a project.

---

## Common gotchas

- **`ModuleNotFoundError: agent`** — the file imports the Day-1 `run_agent` via a `sys.path` insert. If you moved or renamed `day1_foundations/`, update the path at the top of `multi_agent.py`.
- **Empty plan / no findings** — the Strategist sometimes returns prose instead of one-question-per-line. Tighten the system prompt or fall back to a regex split.
- **HITL hangs** — the script reads from `stdin`. If you're running it in a non-interactive context, comment out the `input(...)` line and stream straight through.

---

## Where to take it next

- Swap `MemorySaver` for `SqliteSaver` to persist the run across process restarts.
- Add a Critic node after the Writer (the **Reflection** pattern from slide 26).
- Replace the canned `search_web` in `day1_foundations/tools.py` with Tavily / Serper for live web search.
