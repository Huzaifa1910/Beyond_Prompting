# Beyond Prompting — Agentic AI Bootcamp

> A 2-day, dual-track workshop. Day 1 builds a single-agent research assistant. Day 2 builds a multi-agent research system with human-in-the-loop. Each project is built **twice** — once in Python (LangGraph), once in n8n.

**Canonical deck:** [`slides/Beyond_Prompting.pptx`](./slides/Beyond_Prompting.pptx) (36 slides).
**Walkthrough text:** [`slides/SLIDE_OUTLINE.md`](./slides/SLIDE_OUTLINE.md).

## Quick start (5 minutes)

```bash
# 1. cd into this repo
cd bootcamp

# 2. Create & activate a virtual env (Python 3.11+ required)
python3.11 -m venv venv
source venv/bin/activate                  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your OpenAI key
cp .env.example .env
# open .env and paste your OPENAI_API_KEY

# 5. Day 1 smoke test
cd day1_foundations
python main.py
```

If you see the agent print step-by-step tool calls and a final answer, you're ready.

## What's in the box

| Folder | Day | Track | Contents |
|---|---|---|---|
| `day1_foundations/` | 1 | Code | Single-Agent Research Assistant — 6 chunks (`agent.py`, `tools.py`, `schemas.py`, `executor.py`, `memory.py`, `main.py`). |
| `day2_advanced/` | 2 | Code | Multi-Agent Research System — `multi_agent.py` (Strategist → Researcher → HITL → Writer in LangGraph). |
| `low_code/day1_research_agent.json` | 1 | n8n | Importable workflow that mirrors Day 1's Python project. |
| `low_code/day2_multi_agent.json` | 2 | n8n | Importable workflow that mirrors Day 2's Python project. |
| `low_code/N8N_GUIDE.md` | both | n8n | Step-by-step facilitator guide for both n8n workflows. |
| `slides/` | both | — | `Beyond_Prompting.pptx`, `SLIDE_OUTLINE.md`. v1 deck preserved in `_legacy/`. |
| `capstone/` | bonus | Code | Legacy "Atlas" chatbot (MCP + memory). Optional bonus material. |

## The two projects

### Day 1 — Single-Agent Research Assistant
`day1_foundations/main.py` runs a ReAct agent with three tools (`search_web`, `calculate`, `get_current_time`), JSON tool schemas, an explicit `AgentMemory` class, and a step-capped loop. Built up across 7 slide-numbered steps so attendees can follow along chunk by chunk.

```bash
cd day1_foundations
python main.py "What's 234 * 12 plus the current Unix epoch in seconds?"
```

### Day 2 — Multi-Agent Research System
`day2_advanced/multi_agent.py` wires three specialised agents into a LangGraph state machine: a Strategist that plans, a Researcher that **reuses the Day-1 agent** on each sub-question, and a Writer that synthesises a brief — gated by an `interrupt_before` HITL checkpoint.

```bash
cd day2_advanced
python multi_agent.py "the state of multi-agent AI orchestration in 2026"
```

### Both projects, no code
Import `low_code/day1_research_agent.json` and `low_code/day2_multi_agent.json` into n8n. Same prompts, same tools, visual instead of Python. Step-by-step in [`low_code/N8N_GUIDE.md`](./low_code/N8N_GUIDE.md).

## Pre-workshop checklist

- [ ] Python 3.11+ (`python --version`)
- [ ] OpenAI API key (workshop default model: `gpt-4o-mini`)
- [ ] VS Code or your preferred editor
- [ ] n8n Cloud account **or** Docker installed
- [ ] No GPU needed. No local models.

## License / reuse

This material is written for one facilitator (you). Tweak anything — rename the agents, swap the tools, restyle the slides. The whole point is that it's hackable.
