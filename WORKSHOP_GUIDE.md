# Beyond Prompting
### A 2-Day Agentic AI Bootcamp

> 6 hours total — 3 today, 3 tomorrow. Day 1: a single-agent research assistant. Day 2: a multi-agent system with human-in-the-loop. Each project is built **twice** — once in Python (LangGraph), once in n8n.

> **This file is the long-form facilitator guide.** It covers the v1 deck (`Prompt to Protocol`) hour-by-hour, kept here for theory back-up and the glossary appendix. The current canonical deck and runnable code are the **Beyond Prompting** materials:
>
> - Slides → [`slides/Beyond_Prompting.pptx`](./slides/Beyond_Prompting.pptx) (36 slides)
> - Slide map → [`slides/SLIDE_OUTLINE.md`](./slides/SLIDE_OUTLINE.md)
> - Day 1 project (Python) → [`day1_foundations/`](./day1_foundations/) — `main.py` is the entry point.
> - Day 1 project (n8n) → [`low_code/day1_research_agent.json`](./low_code/day1_research_agent.json)
> - Day 2 project (Python) → [`day2_advanced/multi_agent.py`](./day2_advanced/multi_agent.py)
> - Day 2 project (n8n) → [`low_code/day2_multi_agent.json`](./low_code/day2_multi_agent.json)
> - n8n walkthrough → [`low_code/N8N_GUIDE.md`](./low_code/N8N_GUIDE.md)

---

## Alternate titles (pick your favourite)

1. **Beyond Prompting** — current title. The pitch: most attendees know how to *prompt*; this teaches what comes next.
2. **Prompt to Protocol** — the v1 title; arc from basic prompting to the MCP protocol.
3. **Agent Zero** — zero-to-agent, clean and memorable.
4. **The Agent Playbook** — practical, workshop-friendly.

---

## Who this is for

- People who have used ChatGPT but never coded against an API.
- People who can write a bit of Python and want to build real agents.
- Non-coders who want the **low-code** track (n8n).

Everyone ends Day 2 with **the same chatbot** — one built with code, one built visually. That's the promise of the bootcamp.

---

## What the audience walks away with

By the end they can:

1. Explain in plain English: **LLM, token, context window, tool, agent, memory, RAG, MCP**.
2. Call GPT-4o from Python in 5 lines.
3. Give an AI tools that it can actually use (function calling).
4. Build a **ReAct-style agent** with LangChain + LangGraph.
5. Add a **knowledge base** (RAG) and **long-term memory**.
6. Connect their agent to an **MCP server** — and build one themselves.
7. Build the same thing with **zero code** in **n8n**.

---

## Repo structure

```
bootcamp/
├── WORKSHOP_GUIDE.md          ← this file (your master doc)
├── README.md                  ← quickstart
├── requirements.txt
├── .env.example
│
├── day1_foundations/
│   ├── 01_hello_gpt4o.py           First API call
│   ├── 02_system_prompt.py         Roles & instructions
│   ├── 03_chat_memory.py           Multi-turn conversation
│   ├── 04_structured_output.py     Pydantic + parse()
│   ├── 05_streaming.py             Token streaming
│   ├── 06_single_tool.py           One tool, raw OpenAI
│   ├── 07_multiple_tools.py        Tool dispatch loop
│   └── 08_react_agent.py           The ReAct pattern by hand
│
├── day2_advanced/
│   ├── 09_langchain_agent.py       Agent in 15 lines w/ LangChain
│   ├── 10_langgraph_agent.py       Same thing in LangGraph
│   ├── 11_rag_basics.py            Retrieval-Augmented Generation
│   ├── 12_memory_persistence.py    Threaded memory
│   ├── 13_mcp_client.py            Plug into an MCP server
│   └── 14_mcp_server.py            Build your own MCP server
│
├── capstone/
│   ├── mcp_server.py               Custom MCP server (notes + reminders)
│   ├── tools.py                    The bot's own tools
│   ├── chatbot.py                  The final chatbot ← everything merges here
│   └── README.md
│
├── low_code/
│   └── N8N_GUIDE.md                Build the same bot visually
│
└── slides/
    └── SLIDE_OUTLINE.md            What goes on each slide
```

Every `.py` file in `day1_` and `day2_` is **self-contained** and runnable in under 30 seconds. The capstone imports from `tools.py` and `mcp_server.py` but nothing else — the earlier scripts stay as teaching artifacts.

---

## Pre-workshop setup (send 48 hours before)

Attendees (code track) need:

1. Python 3.11+
2. An OpenAI API key with GPT-4o access
3. A code editor (VS Code recommended)

Attendees (no-code track) need:

1. A free n8n Cloud account (or Docker installed for self-host)
2. The same OpenAI API key

```bash
# One-time setup
git clone <your-repo-url> bootcamp
cd bootcamp
python3.11 -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# paste your OpenAI key into .env
```

That's it. No GPUs, no Docker, no local models. The whole bootcamp runs on an API key and a laptop.

---

# The Glossary (read this twice)

This is the most important page in the doc. Every definition is written so **a 5-year-old or a 55-year-old** gets it. No statistics, no jargon.

### LLM — Large Language Model
**What it is**: A super-smart autocomplete. You type words, it predicts what words come next. It has read billions of pages of text, so its guesses sound like a real person.
**Example**: You type "The capital of France is". It predicts "Paris". That's it. Everything else — chatbots, agents, Cursor — is built on top of this one trick.
**Mental model**: a very well-read parrot that's amazing at finishing your sentences.

### Token
**What it is**: A chunk of text the model reads. Not quite a word, not quite a letter.
**Rule of thumb**: 1 token ≈ 4 characters ≈ ¾ of a word. The word "unbelievable" is 3 tokens. "Hi" is 1.
**Why you care**: You pay per token. You're limited by tokens.

### Context window
**What it is**: How much the AI can hold in its head at one time. Think of it as a whiteboard.
**Example**: GPT-4o's whiteboard fits ~128,000 tokens (~300 pages of a novel). Once full, the oldest stuff gets erased.
**Gotcha**: Things in the **middle** of a big context get forgotten first. Put important stuff at the start or end.

### Prompt
**What it is**: The text you send to the AI. That's the whole thing.
**Types**:
- **System prompt**: the AI's job description. "You are a helpful tutor." Set once.
- **User prompt**: what the user actually asked. "What is an agent?"

### Chat message roles
Three labels every API call uses:
- `system` — the job description
- `user` — what the human said
- `assistant` — what the AI said (you append this to keep memory)

### Tool (a.k.a. function calling)
**What it is**: A Python function the AI is allowed to call.
**Why**: The AI can't actually check the weather, send an email, or query a database. It can only predict text. Tools give it hands.
**How it works**: You describe your function in JSON. The AI reads the description, and when it decides it needs that function, it gives you back the function name and arguments. **You** run the function and give the result back.

### Agent
**What it is**: An LLM in a loop with tools.
**The loop**: Think → pick a tool → run the tool → look at the result → think again → repeat until done.
**Plain-English definition**: An AI that can actually do things, not just talk.

### ReAct
Short for **Reason + Act**. The most common agent pattern. The AI alternates between "reasoning" (a thought) and "acting" (calling a tool). It's what's happening under the hood of almost every framework.

### Memory
**Short-term memory**: the conversation history you stuff into the context window. Works while the chat is open.
**Long-term memory**: saved to a database so the AI remembers you **tomorrow**. Usually a key-value store or a vector DB.

### Embedding
**What it is**: A list of numbers that represents the *meaning* of a piece of text. Two sentences with similar meaning have similar number lists.
**Why you care**: It's how computers "search by meaning" instead of "search by keyword". Google "dog pictures" and find posts that only say "puppy" — that's embeddings.

### Vector database
A database that stores embeddings and lets you ask *"what's most similar to this?"* Popular ones: Chroma, Pinecone, Qdrant, pgvector.

### RAG — Retrieval-Augmented Generation
**What it is**: Giving the AI a cheat sheet before it answers.
**How**: (1) You dump your documents into a vector DB. (2) When the user asks a question, you find the 3 most relevant chunks. (3) You paste them into the prompt and say "answer using this."
**Why**: The AI stops hallucinating and starts citing your docs.

### Framework (LangChain, LangGraph, CrewAI, ...)
**Plain-English**: Libraries that save you from writing the boring wiring every time.
- **LangChain**: a big Swiss-army toolkit — tools, prompts, LLMs, retrievers.
- **LangGraph**: LangChain's cousin, specialized for agent loops and multi-step flows.
- **CrewAI / AutoGen**: opinionated frameworks for teams of agents.

In this bootcamp we use **LangChain + LangGraph** because they're the closest to the raw primitives.

### MCP — Model Context Protocol
**What it is**: A universal USB port for AI tools.
**Before MCP**: every time you wanted Claude, GPT, or Gemini to use a tool, you had to wire it up custom for each one.
**With MCP**: you wrap your tool as an MCP server once. Any MCP-compatible app (Claude Desktop, Cursor, your own agent) can plug in and use it.
**Why it matters**: it's becoming the standard. Learning it now is like learning HTTP in 1995.
**In this bootcamp**: we build one MCP server (`capstone/mcp_server.py`) and connect our chatbot to it.

### Low-code / No-code tool
A drag-drop canvas where you build the same flows visually. For this bootcamp we use **n8n** — it has a native AI Agent node, supports tool calling, and has an MCP integration. Same concepts, no typing.

---

# Day 1 — Foundations: Talking to the Brain

**Goal by end of day**: attendees can build an AI that uses tools they defined.

Each section is **15 min theory + 15 min code walkthrough + 15 min "try it yourself"**.

---

## Hour 1 — What even is an LLM? (no code)

Slides only. Use the glossary above.

**Key points to hammer**:
- An LLM is just a text predictor.
- It has no memory between calls unless *you* give it memory.
- It cannot do anything — it can only output text. Everything else (tools, agents, MCP) is scaffolding around this fact.

**Live demo**: open the OpenAI playground, type "The capital of France is", hit generate. Done. That's an LLM.

**Ask the room**: "If the AI just predicts text, how does ChatGPT seem so smart?" — use this to tee up prompt engineering.

---

## Hour 2 — Your first API call

**File**: `day1_foundations/01_hello_gpt4o.py`

```python
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "Explain 'agent' like I'm 5, in 2 sentences."}
    ],
)

print(response.choices[0].message.content)
```

**Teach**:
- `messages` is just a list of dicts. `role` is `system` / `user` / `assistant`.
- `response.choices[0].message.content` is the actual text.
- That's 90% of what you'll ever do with the API.

**File**: `02_system_prompt.py` — same thing with a `system` message. Show how changing the system prompt changes the personality completely.

**File**: `03_chat_memory.py` — a `while True` loop that keeps appending to a `messages` list. **This is all conversation memory is** — no magic.

---

## Hour 3 — Making it useful: structured output & streaming

**File**: `04_structured_output.py`

Teach how to make the AI return **typed Python objects** instead of a blob of text. This is how real apps consume AI.

```python
from pydantic import BaseModel

class Person(BaseModel):
    name: str
    age: int
    city: str

response = client.beta.chat.completions.parse(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Alice, 30, lives in Paris."}],
    response_format=Person,
)
person = response.choices[0].message.parsed
print(person.name, person.age)
```

**File**: `05_streaming.py` — show tokens appearing live. This is what makes ChatGPT feel fast.

---

## Hour 4 — Tools: giving the AI hands

**File**: `06_single_tool.py`

The **single most important concept** in the whole bootcamp. Explain in this order:

1. LLMs can't do anything. They only output text.
2. But we can tell the LLM: "here's a function called `get_weather`, it takes a `city`."
3. The LLM responds with: *"I'd like to call `get_weather(city='Tokyo')`."* (As structured JSON, not natural language.)
4. **Your code** runs the function and sends the result back.
5. The LLM then writes the final answer using that result.

**Code flow** (in the file):

```python
# 1. Define a plain Python function
def get_weather(city: str) -> str:
    return f"{city}: sunny, 24°C"

# 2. Describe it to the model as JSON schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    },
}]

# 3. Call the model, let it request the tool
# 4. Run the tool yourself
# 5. Send the result back and get the final answer
```

**File**: `07_multiple_tools.py` — same idea with 3 tools and a dispatch `dict`. Shows how the loop generalizes.

---

## Hour 5 — The ReAct loop

**File**: `08_react_agent.py`

Now we put the tool-calling logic in a `while` loop: the model may call tool → tool → tool before producing a final answer. This is an **agent**.

Teach them: *"everything fancy you'll see — LangChain, LangGraph, CrewAI — is a dressed-up version of this loop."*

This is the **bridge moment** — now they know what frameworks are doing underneath.

---

## Hour 6 — Wrap Day 1

- Group exercise: add a 4th tool (e.g. `get_time`, `flip_coin`) to `07_multiple_tools.py`.
- Quick Q&A.
- Preview Day 2: "tomorrow we take this loop, plug it into LangGraph, add memory, add RAG, and connect it to the outside world via MCP."

---

# Day 2 — Building the Real Thing

**Goal by end of day**: attendees have a chatbot that uses their own Python tools **and** an MCP server, with memory, running on GPT-4o.

---

## Hour 7 — LangChain & LangGraph: the same thing with less code

**File**: `09_langchain_agent.py`

Rebuild yesterday's ReAct agent using LangChain's `create_tool_calling_agent`. Same behavior, a third of the code.

```python
from langchain_core.tools import tool

@tool
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    return f"{city}: sunny, 24°C"
```

The `@tool` decorator reads your **docstring** as the description and your **type hints** as the schema. No JSON to write.

**File**: `10_langgraph_agent.py`

```python
from langgraph.prebuilt import create_react_agent
agent = create_react_agent(llm, [get_weather, add_numbers])
```

Two lines. Done. Explain: LangGraph is built for agent loops — it handles the state, the retries, the tool dispatch.

---

## Hour 8 — Giving the agent knowledge (RAG)

**File**: `11_rag_basics.py`

Three-step recipe, covered in the glossary above:

1. Split docs → 2. Embed & store in Chroma → 3. Retrieve top-K → 4. Feed to LLM.

Use `create_retrieval_chain` so there's no class-heavy boilerplate:

```python
chain = create_retrieval_chain(retriever, doc_chain)
chain.invoke({"input": "How long is the bootcamp?"})
```

Keep the dataset tiny (5 docs) so focus stays on the concept.

---

## Hour 9 — Memory that survives

**File**: `12_memory_persistence.py`

Use LangGraph's `MemorySaver` checkpointer. A `thread_id` is all you need:

```python
config = {"configurable": {"thread_id": "user-alice"}}
agent.invoke({"messages": [...]}, config)   # first turn
agent.invoke({"messages": [...]}, config)   # remembers turn 1
```

Swap `MemorySaver` for `SqliteSaver` and it survives restarts. That's it — no custom DB class.

---

## Hour 10 — MCP: the universal adapter

Biggest concept of Day 2. Teach in 2 halves.

### Part A — Using an MCP server someone else built

**File**: `13_mcp_client.py`

Use `langchain-mcp-adapters` to pull tools from any MCP server (e.g. the official filesystem server) and hand them to your agent. The agent doesn't know or care they came from MCP.

### Part B — Building your own MCP server

**File**: `14_mcp_server.py`

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bootcamp-server")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

if __name__ == "__main__":
    mcp.run()
```

Run it with `python 14_mcp_server.py` and show Claude Desktop (or an MCP client) calling it.

**Key insight for the audience**: *the same `@mcp.tool()`-decorated function is now usable from Claude Desktop, Cursor, your LangChain agent, and any future MCP-compatible app — without changing a line of code.* That's the whole pitch of MCP.

---

## Hour 11 — The Capstone: everything in one file

**Folder**: `capstone/`

The final chatbot:

- Chat loop in the terminal
- GPT-4o
- Three of **its own tools** (`tools.py`): `get_weather`, `add_numbers`, `save_note`
- Connects to **our MCP server** (`mcp_server.py`) which exposes `list_notes`, `delete_note`, `set_reminder`
- Memory via LangGraph's `MemorySaver`
- Streaming output

**What the audience sees**:

```
You: remind me to call mom tomorrow
Bot: ✅ Saved. (used set_reminder via MCP)

You: what notes do I have?
Bot: You have 1 note: "call mom tomorrow". (used list_notes via MCP)

You: what's 234 * 12?
Bot: 2808. (used add_numbers from your own tools)
```

Every capability they learned, in one bot.

---

## Hour 12 — Low-code track & ship-it time

Split the room:

- **Coders** → polish their capstone, add a tool of their own.
- **Everyone** → open n8n and build the **same bot** visually (see `low_code/N8N_GUIDE.md`).

Close with: *"you've now seen both paths. Pick the one that fits the team you're working with."*

---

# The Low-Code Track: why n8n?

I evaluated four options:

| Tool | Pros | Cons |
|---|---|---|
| **n8n** ✅ | Free/self-host, native AI Agent node (LangChain under the hood), tool calling, MCP support, massive ecosystem of integrations, huge community. | Slight learning curve for the canvas. |
| Flowise | Pure LangChain visual, drag-drop chains. | Narrower focus — great for chains, less great for full business workflows. |
| Dify | Full chatbot platform, nice UI. | More "product" than "tool" — harder to customize below the UI. |
| Make / Zapier | Easiest for pure automation. | Weaker AI agent primitives, less control over tool calling. |

**Recommendation**: teach **n8n** as the primary no-code track. Mention Flowise as the "pure agent builder" alternative for future exploration.

The `low_code/N8N_GUIDE.md` walks through building the same chatbot in n8n:

1. Trigger node (Chat)
2. AI Agent node (model = GPT-4o)
3. Tool nodes (HTTP Request → weather API, Code node → calculator)
4. MCP Client node (connects to the same `mcp_server.py` from the code track)
5. Memory node (Window Buffer Memory)

Same architecture, no Python.

---

# Slide deck outline

Full outline is in `slides/SLIDE_OUTLINE.md`. Each hour maps to ~8–10 slides. The file is structured so you can paste each slide into Keynote/PowerPoint/Google Slides.

**Deck shape**:
- Day 1: ~50 slides
- Day 2: ~50 slides
- Glossary appendix: 15 slides (one term per slide — use these as "refresher" cards)

---

# Facilitator tips

1. **Always run the code live.** Don't screenshot it. When something breaks, debug on stage — it's the most valuable part of the workshop.
2. **Type out the first 3 scripts by hand**, then switch to opening prepared files. Keeps the pace honest.
3. **The tools-calling moment (Hour 4) is the "aha"**. Slow down there. If they don't get it, nothing on Day 2 will land.
4. **MCP is the other big "aha"**. Frame it as USB for AI — the metaphor lands.
5. **Skip the math.** Don't write out Q/K/V, don't explain attention. It doesn't help anyone build an agent.
6. **Every hour ends with a 10-minute exercise.** People retain 10× more when they type something themselves.

---

# After the workshop

Hand attendees:

1. This repo (they keep it).
2. A cheat-sheet PDF (generate from the glossary section).
3. Links:
   - OpenAI docs: https://platform.openai.com/docs
   - LangGraph docs: https://langchain-ai.github.io/langgraph/
   - MCP spec + server list: https://modelcontextprotocol.io/
   - n8n AI templates: https://n8n.io/workflows/?categories=AI

Suggest a 7-day follow-up challenge: **"Ship one agent that saves you 15 minutes a day."**

---

# Appendix — requirements.txt (pinned)

See `requirements.txt` in the repo root. Versions are pinned to what's stable as of early 2026 and work together without dependency conflicts.

---

*End of guide. Go build the repo — every file referenced here is scaffolded and ready to run.*
