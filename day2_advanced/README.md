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

## Common gotchas

- **`ModuleNotFoundError: agent`** — the file imports the Day-1 `run_agent` via a `sys.path` insert. If you moved or renamed `day1_foundations/`, update the path at the top of `multi_agent.py`.
- **Empty plan / no findings** — the Strategist sometimes returns prose instead of one-question-per-line. Tighten the system prompt or fall back to a regex split.
- **HITL hangs** — the script reads from `stdin`. If you're running it in a non-interactive context, comment out the `input(...)` line and stream straight through.

---

## Where to take it next

- Swap `MemorySaver` for `SqliteSaver` to persist the run across process restarts.
- Add a Critic node after the Writer (the **Reflection** pattern from slide 26).
- Replace the canned `search_web` in `day1_foundations/tools.py` with Tavily / Serper for live web search.
