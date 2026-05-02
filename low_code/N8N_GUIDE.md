# The No-Code Track — n8n

The bootcamp ships **two importable n8n workflows** that mirror the Python projects exactly. Same architecture, same prompts, same agent loop — just visual instead of code.

| Day | Project | Python file | n8n file |
|---|---|---|---|
| 1 | Single-Agent Research Assistant | `day1_foundations/main.py` | `day1_research_agent.json` |
| 2 | Multi-Agent Research System | `day2_advanced/multi_agent.py` | `day2_multi_agent.json` |

---

## Setup (5 minutes — once)

**Option A — n8n Cloud** (zero install)
1. Sign up at <https://n8n.io> (free tier includes the AI nodes).
2. Open a new blank workflow.

**Option B — self-host with Docker**
```bash
docker run -it --rm --name n8n \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```
Open <http://localhost:5678>.

**Add your OpenAI credential**

`Settings → Credentials → New → OpenAI → paste API key`. Note the credential's name — you'll attach it to the AI nodes after import.

---

## Day 1 — Single-Agent Research Assistant

### What you're building (mirrors slide 21)

```
 Chat Trigger → AI Agent ──┬── Tool: search_web (HTTP, DuckDuckGo)
                           ├── Tool: calculate (Code, JS)
                           ├── Tool: get_current_time (Code, JS)
                           └── Window Buffer Memory (10 turns)
```

### Step-by-step

1. **Import the workflow.** In n8n: top-right → **Import from File** → choose `low_code/day1_research_agent.json`. You'll see seven nodes wired to the AI Agent.
2. **Attach your OpenAI credential.** Open the **OpenAI Chat Model** node → Credentials dropdown → pick the credential you created in setup. The model field is already set to `gpt-4o-mini`.
3. **Activate the chat UI.** Open the **Chat Trigger** node → toggle **"Make Chat Publicly Available"** → click **Save**.
4. **Run it.** Hit **Execute Workflow** → click the chat icon → try the prompts:
   - "What's 234 \* 12 plus the current Unix epoch in seconds?"
   - "Search for the biggest trends in Agentic AI this year."
   - "What time is it right now? Then calculate (3600 \* 24 \* 14) + 7."

### Show-the-audience moments

- **After the AI Agent settles.** "Notice it has slots for *Model*, *Memory*, and *Tools*. That's literally the three things we wrote by hand in `agent.py` — the LLM call, the `AgentMemory` class, the `TOOL_REGISTRY`."
- **On the search_web HTTP tool.** "`{{ $fromAI('query') }}` is how n8n says *the AI fills this in*. It's the same as our JSON tool schema — visualised."
- **On Window Buffer Memory.** "This is the n8n analogue of `memory.py`. Last 10 turns kept in RAM. Swap to a Redis-backed memory for persistence."

---

## Day 2 — Multi-Agent Research System

### What you're building (mirrors slide 34)

```
Chat Trigger → Strategist Agent → Split Sub-Questions ──┐
                                                         │ (loops over each)
                       ┌────────────────────────────────┘
                       ▼
              Researcher Agent ──── Tool: search_web
                       │
                       ▼
              Aggregate Findings → HITL · Wait for Approval → Writer Agent → Format Brief
```

This is a 1:1 visual translation of `day2_advanced/multi_agent.py`:
- Strategist Agent ↔ `strategist_node`
- Split Sub-Questions (Code) + Researcher Agent loop ↔ `researcher_node` calling `run_agent`
- HITL Wait ↔ `interrupt_before=["writer"]`
- Writer Agent ↔ `writer_node`
- Code nodes (Split / Aggregate / Format) ↔ the `TypedDict` state fields

### Step-by-step

1. **Import the workflow.** Top-right → **Import from File** → `low_code/day2_multi_agent.json`. Twelve nodes appear.
2. **Attach OpenAI credentials to all three model nodes.**
   - **OpenAI Chat Model · Strategist**
   - **OpenAI Chat Model · Researcher**
   - **OpenAI Chat Model · Writer**

   Each can use the same credential. The temperatures are intentionally different (0 → 0.2 → 0.4) to encourage planning rigor and writing fluency.
3. **Activate the Chat Trigger.** Same as Day 1: open the Chat Trigger → "Make Chat Publicly Available" → Save.
4. **Note the HITL webhook URL.** Open the **HITL · Wait for Approval** node and copy the **Webhook URL**. After the Researcher finishes you'll need to POST to this URL to resume.
5. **Run it.** Hit **Execute Workflow** → open chat → submit a topic, e.g. *"the state of multi-agent AI orchestration in 2026"*.
6. **Approve when ready.** When execution pauses, inspect the Aggregate Findings node's output. Then either:
   - **From the n8n UI**: hover the Wait node → click *Resume*.
   - **From a terminal**: `curl -X POST <webhook-url>` (use the URL you copied in step 4).
7. **Read the brief.** The Writer node finishes, the Format Brief node returns the final markdown.

### Show-the-audience moments

- **On the Strategist Agent.** "Same `gpt-4o-mini`, same `temperature=0`. The system prompt is the only difference between this and the Researcher. Specialisation is just prompt-scoping."
- **On Split Sub-Questions.** "This Code node is the n8n equivalent of a `for question in plan:` loop. n8n loops via fan-out — each item runs the next node once."
- **On the HITL Wait.** "**This is the most important node in the whole bootcamp.** Production agents without an HITL gate are accidents waiting to happen. The Wait node turns one webhook hit into the green-light."
- **On Aggregate Findings.** "This is our `TypedDict` `findings` field, just visualised. The state-machine pattern is alive and well — it's just done with Code nodes instead of LangGraph."

---

## When to reach for code, when to reach for n8n (slide 35)

| | LangGraph (code) | n8n (no-code) |
|---|---|---|
| Complex conditional logic | ✅ | ⚠️ harder |
| Performance / latency-critical paths | ✅ | ⚠️ extra hops |
| Deep testing + CI integration | ✅ | ⚠️ manual |
| Heavy customization of agent behaviour | ✅ | ⚠️ |
| Fast prototyping + stakeholder demos | ⚠️ | ✅ |
| Non-engineers own part of the workflow | ⚠️ | ✅ |
| Heavy integration surface (100+ APIs) | ⚠️ | ✅ |
| Easier self-host + GUI debugging | ⚠️ | ✅ |

**Workshop answer:** prototype in n8n, productize in code. Many teams run both in parallel.

---

## Alternatives (30-second survey)

- **Flowise** (<https://flowiseai.com>) — pure LLM-chain drag-drop. Simpler than n8n if you don't need the 100+ integrations.
- **Dify** (<https://dify.ai>) — full chatbot platform with built-in RAG and a deployed chat UI. Great for shipping customer-facing bots.
- **LangFlow** (<https://langflow.org>) — visual LangChain. A bridge for people who'll eventually drop into Python.
