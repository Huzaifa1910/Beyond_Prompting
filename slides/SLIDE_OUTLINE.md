# Slide Outline — Beyond Prompting

> **Canonical deck:** `slides/Beyond_Prompting.pptx` (37 slides, 6 hours over 2 days)
>
> Older v1 deck (`Prompt to Protocol`, 21 slides) is preserved in `slides/_legacy/` for reference.

> **Slide numbering note.** The deck now opens with a 2-slide intro: slide 1 (title) → slide 2 ("Meet Your Host" — facilitator bio). Every numbered slide below shifts by +1 from the original Beyond Prompting deck, e.g. "What You'll Build" is now slide 3 and the closing thank-you is slide 37.

> **Slide 2 — Meet Your Host.** Software Engineer at TallyMarks Consulting (TMC). 4 research contributions including the published *Annotated intraoral image dataset for dental-caries detection* (Nature Scientific Data, 2025, with The Aga Khan University & Hospital). Microsoft Learn Student Ambassador (β, campus lead). Founder of SnapNtrade. CS, University of Karachi.

---

## DAY 1 — Foundations & First Agent (Hours 1–3)

### Hour 1 — Theory: What makes AI agentic? (slides 4–11)

| # | Slide | Talking points |
|---|---|---|
| 4 | Section header — Day 1 · Hour 1 | Lock everyone on the same vocabulary in 60 minutes. |
| 5 | The Spectrum of AI | Five waves: Rule-based → Classical ML → Deep Learning → GenAI → Agentic. Each layered on the last. |
| 6 | GenAI vs Agentic | Same model, different behaviour. The shift, in one word: **LOOP**. |
| 7 | A Working Definition | "An LLM autonomously decides a sequence of actions in pursuit of a goal, and can revise its plan." |
| 8 | Six Core Characteristics | Autonomy · Goal-orientation · Reasoning · Tool use · Memory · Self-reflection. |
| 9 | Basic Architecture | 6 layers: Perception → Reasoning Core → Planning → Tools → Memory → Reflection. Maps onto the code. |
| 10 | LLM Essentials | Tokens · Context window · Tool calling · Parameters. |
| 11 | Choosing an LLM | Decision table. Workshop default: `gpt-4o-mini` (cheap, fast, reliable tool calling). |

### Hour 2 — Code chunks: build the agent (slides 12–18)

The 6 chunks map 1:1 onto the 6 architectural layers from slide 9.

| # | Step | File | What gets built |
|---|---|---|---|
| 13 | 1 | `day1_foundations/agent.py` | `ask_llm()` — single LLM call. *Not yet agentic.* |
| 14 | 2 | `day1_foundations/tools.py` | Plain Python functions: `get_current_time`, `search_web`, `calculate`. |
| 15 | 3 | `day1_foundations/schemas.py` | JSON tool schemas — the contract the LLM reads. |
| 16 | 4 | `day1_foundations/executor.py` | `TOOL_REGISTRY` + `execute_tool()` with try/except. |
| 17 | 5 | `day1_foundations/memory.py` | `AgentMemory` class wrapping the messages list. |
| 18 | 6 | `day1_foundations/agent.py` | `run_agent()` — the ReAct loop. The heart of the agent. |

### Hour 3 — Project #1: Single-Agent Research Assistant (slides 19–22)

| # | Slide | Deliverable |
|---|---|---|
| 19 | Section header — Day 1 · Hour 3 | "Two paradigms, same agent." |
| 20 | Step 7 — Project #1 (code) | `day1_foundations/main.py` runs the assembled agent. |
| 21 | Project #1 — In n8n | Import `low_code/day1_research_agent.json`. Identical logic, dragged. |
| 22 | Day 1 Wrap | "You built an agent. Twice." |

---

## DAY 2 — Multi-Agent & Capstone (Hours 1–3)

### Hour 1 — Multi-agent orchestration (slides 23–27)

| # | Slide | Talking points |
|---|---|---|
| 23 | Section header — Day 2 · Hour 1 | Pure-theory hour. Then 2 hours hands-on. |
| 24 | Why Multi-Agent? | Specialists beat generalists on complex tasks. |
| 25 | LangGraph | Nodes + edges + shared state. State machines for agents. |
| 26 | Design Patterns | Reflection · Planning · Human-in-the-Loop · Multi-agent collab. |
| 27 | Evaluation | Plan quality · Tool correctness · Faithfulness · Cost & latency. |

### Hour 2 — Project #2 in LangGraph (slides 28–32)

| # | Step | File | What gets built |
|---|---|---|---|
| 29 | Architecture | — | Strategist → Researcher → Writer (HITL gated). |
| 30 | 8 | `day2_advanced/multi_agent.py` | `ResearchState` TypedDict. The shared blackboard. |
| 31 | 9 | `day2_advanced/multi_agent.py` | Three node functions. Researcher reuses Day-1 `run_agent`. |
| 32 | 10 | `day2_advanced/multi_agent.py` | Graph assembly + `interrupt_before=["writer"]` checkpoint. |

### Hour 3 — Project #2 in n8n + retrospective (slides 33–36)

| # | Slide | Deliverable |
|---|---|---|
| 33 | Section header — Day 2 · Hour 3 | "Same system, dragged." |
| 34 | Project #2 in n8n | Import `low_code/day2_multi_agent.json`. LangGraph → n8n mapping table. |
| 35 | Code vs No-Code | When to reach for which. "Prototype in n8n, productize in code." |
| 36 | Beyond Prompting — Thank you | Recap + Q&A. |

---

## File map (matches the slide call-outs)

```
bootcamp/
├── slides/
│   ├── Beyond_Prompting.pptx          # canonical deck (36 slides)
│   ├── SLIDE_OUTLINE.md               # this file
│   └── _legacy/                       # archived v1 deck
├── day1_foundations/
│   ├── agent.py                       # Steps 1 & 6
│   ├── tools.py                       # Step 2
│   ├── schemas.py                     # Step 3
│   ├── executor.py                    # Step 4
│   ├── memory.py                      # Step 5
│   ├── main.py                        # Step 7 — Project #1
│   ├── README.md                      # how to run
│   └── _legacy_scripts/               # archived 01-08 numbered files
├── day2_advanced/
│   ├── multi_agent.py                 # Steps 8-10 — Project #2
│   ├── README.md                      # how to run
│   └── _legacy_scripts/               # archived 09-14 numbered files
├── low_code/
│   ├── day1_research_agent.json       # importable n8n workflow
│   ├── day2_multi_agent.json          # importable n8n workflow
│   └── N8N_GUIDE.md                   # step-by-step for both
├── capstone/                          # legacy Atlas chatbot (kept for reference)
└── README.md
```
