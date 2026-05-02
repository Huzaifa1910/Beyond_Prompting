# Slide Outline — Prompt to Protocol

Paste each bullet group as one slide. Target density: **3–5 bullets per slide, one idea per slide.** Total ≈ 110 slides for both days including the glossary appendix. Don't use all of them — pick the pace that fits your room.

---

## Opening (5 slides)

### 1. Title
- **Prompt to Protocol**
- A 2-Day Agentic AI Bootcamp
- Your name + date

### 2. The promise
- Day 1: you call GPT-4o from Python.
- Day 2: you ship a chatbot with tools + memory + MCP.
- Every attendee leaves with the same working bot.

### 3. Who this is for
- Used ChatGPT. Want to build with it.
- Some Python, or none (we have a no-code track).
- Not looking for math — looking for craft.

### 4. Two tracks, one destination
- **Code track**: Python + LangChain + LangGraph.
- **No-code track**: n8n.
- Same concepts. Same final bot.

### 5. House rules
- Stop me if it's unclear.
- Type along. Retention doubles.
- Every hour ends with 10 min of you building.

---

## HOUR 1 — What an LLM actually is (8 slides)

### 6. One sentence
- An LLM is a very well-read autocomplete.

### 7. The one trick
- Predict the next token.
- That's the whole model.
- Everything else is scaffolding.

### 8. Token, in plain English
- A chunk of text. ~4 characters, ~¾ of a word.
- You pay per token. You're limited by tokens.

### 9. Context window
- The whiteboard the AI can see.
- GPT-4o fits ~128,000 tokens.
- When it's full, old stuff gets erased.

### 10. "Lost in the middle"
- Stuff in the *middle* of a long context gets forgotten first.
- Put important things at the start or end.

### 11. The three roles
- `system` — the AI's job description.
- `user` — what the human said.
- `assistant` — what the AI said.

### 12. It has no memory
- Between API calls: nothing.
- Every call is a blank slate.
- YOU give it memory by resending the history.

### 13. Live demo
- Open OpenAI Playground.
- Type "The capital of France is".
- Hit generate.
- Demystified.

---

## HOUR 2 — Your first API call (6 slides)

### 14. The whole SDK, in one block
- `client = OpenAI()`
- `client.chat.completions.create(model="gpt-4o", messages=[...])`
- `response.choices[0].message.content`

### 15. Walk: `01_hello_gpt4o.py`
- Five working lines.
- Change the user message. See it respond.

### 16. The system prompt
- Same question. Different personality.
- Walk: `02_system_prompt.py`.

### 17. Conversation = a growing list
- Append user message → call → append assistant reply → repeat.
- That's all "memory" is, for now.

### 18. Walk: `03_chat_memory.py`
- Live chat loop. Show how the history grows.

### 19. Exercise (10 min)
- Change the system prompt to turn Atlas into a pirate.
- Then into a Shakespearean actor.
- Share your favourite.

---

## HOUR 3 — Structured output & streaming (5 slides)

### 20. Why structured output matters
- Real apps consume JSON, not prose.
- Guess vs. guarantee.

### 21. Pydantic + `parse()`
- Define a class.
- Hand it to OpenAI.
- Get back a typed Python object.

### 22. Walk: `04_structured_output.py`
- Extract people from a paragraph.
- Show the typed object in the debugger / print.

### 23. Streaming = `stream=True`
- Tokens arrive as they're generated.
- This is why ChatGPT feels fast.

### 24. Walk: `05_streaming.py`
- Live demo of tokens appearing.

---

## HOUR 4 — THE BIG ONE: Tools (10 slides — slow down here)

### 25. Problem
- AI can't check weather, send emails, hit DBs.
- It can only output text.

### 26. The trick
- Describe a Python function to the model.
- The model *asks* to call it (as structured JSON).
- YOUR code runs it. YOU send the result back.

### 27. The 5-step dance
1. Define the function.
2. Describe it in JSON.
3. Call model with tools=[...].
4. Run the tool yourself.
5. Send result back → model writes final answer.

### 28. Diagram
- `user → model → (tool call) → your code → tool result → model → final answer`

### 29. Walk: `06_single_tool.py`
- Line-by-line. Don't skip any.

### 30. Critical point
- The model does NOT run the function.
- The model only outputs text.
- You are the runtime.

### 31. Multiple tools
- Dict maps name → function.
- Model picks whichever fits.

### 32. Walk: `07_multiple_tools.py`
- 3 tools, 4 questions, model picks correctly.

### 33. Exercise (15 min)
- Add a 4th tool: `flip_coin()` or `roll_dice(sides: int)`.
- Ask a question that needs two tools.

### 34. Takeaway
- Tools give the AI hands.
- Everything on Day 2 stands on this.

---

## HOUR 5 — The ReAct loop (6 slides)

### 35. One more step
- What if the AI needs to call tools *in sequence*?
- Call A → see result → call B → see result → answer.

### 36. The loop
- `while the model is still asking for tools: run them, send results back.`
- That's it. That's an agent.

### 37. Walk: `08_react_agent.py`
- Show the `for step in range(max_steps)` loop.

### 38. The frameworks you'll hear about
- LangChain. LangGraph. CrewAI. AutoGen.
- All of them wrap THIS loop.

### 39. Why use a framework?
- Less boilerplate.
- Safety rails (retries, timeouts, logging).
- Composability.

### 40. Day 1 recap
- LLM is a text predictor.
- Tools give it hands.
- ReAct loop = agent.

---

## HOUR 6 — Wrap Day 1 (4 slides)

### 41. Today's scoreboard
- 8 runnable scripts.
- You built an agent from scratch. Twice.

### 42. What tomorrow looks like
- Same agent, in LangChain → LangGraph.
- Memory. Knowledge (RAG). MCP.
- Finish with a full chatbot.

### 43. Homework (optional, 20 min)
- Add one more tool to module 07.
- Get it to chain two tools.

### 44. Goodnight

---

## DAY 2 OPENING (3 slides)

### 45. Welcome back
- Yesterday: the guts.
- Today: the skin.

### 46. Today's arc
- Frameworks → RAG → memory → MCP → capstone.

### 47. Remember this
- Everything today wraps what you already built.
- If it's confusing, it's dressed-up ReAct.

---

## HOUR 7 — LangChain & LangGraph (8 slides)

### 48. The `@tool` decorator
- Docstring becomes description.
- Type hints become schema.
- No more JSON by hand.

### 49. Walk: `09_langchain_agent.py`
- Compare to `08_react_agent.py`. Same output. A third the code.

### 50. `AgentExecutor`
- Handles the loop.
- Verbose mode prints every step.

### 51. LangGraph
- LangChain's cousin for agent loops.
- `create_react_agent` is your new best friend.

### 52. Walk: `10_langgraph_agent.py`
- Literally two lines.

### 53. When to use which
- LangChain: simple agents, chains.
- LangGraph: memory, multi-step, custom routing.

### 54. Verbose mode
- Print every step. Essential for debugging.

### 55. Exercise
- Port your module-07 extra tool to LangGraph.

---

## HOUR 8 — RAG (8 slides)

### 56. The cheat-sheet idea
- Student taking an open-book test.
- Look things up before answering.

### 57. Embeddings
- Text → list of numbers.
- Similar meaning → similar numbers.

### 58. Vector database
- Stores embeddings.
- Answers "what's most similar?" fast.

### 59. The 3-step recipe
1. Split docs.
2. Embed + store.
3. Retrieve top-K, stuff into prompt.

### 60. Walk: `11_rag_basics.py`
- 30 lines end to end.

### 61. When RAG saves you
- Private data.
- Up-to-date data.
- Citable answers.

### 62. When RAG fails
- Bad chunks → bad answers.
- Retrieval is where RAG lives or dies.

### 63. Exercise
- Add 3 of your own docs. Ask a question only they can answer.

---

## HOUR 9 — Real memory (6 slides)

### 64. Short-term vs long-term
- Short: messages list. Gone on restart.
- Long: saved somewhere. Survives.

### 65. LangGraph checkpointers
- `MemorySaver` — in RAM.
- `SqliteSaver` — on disk.
- Swap one line.

### 66. thread_id
- One ID per user / conversation.
- Think of it as the chat session key.

### 67. Walk: `12_memory_persistence.py`
- Turn 1: "My name is Alice."
- Turn 2: "What's my name?" → Alice.
- New thread: forgot.

### 68. Production pattern
- `thread_id = user.id` (for DMs).
- `thread_id = channel.id + user.id` (for channels).

### 69. Exercise
- Swap MemorySaver → SqliteSaver. Prove it survives a restart.

---

## HOUR 10 — MCP (12 slides — this is the second big moment)

### 70. The problem MCP solves
- Every tool had to be re-wired for every app.
- Claude, Cursor, your agent — three integrations for ONE tool.

### 71. The MCP idea
- One protocol. Any client. Any server.
- USB for AI tools.

### 72. Picture
- One MCP server in the middle.
- Claude Desktop, Cursor, VS Code, your agent — all plug in.

### 73. Servers and clients
- **Server**: exposes tools.
- **Client**: an AI app that uses them.
- You'll build both today.

### 74. FastMCP
- Python library. Decorator-based.
- Same `@tool` feel you already know.

### 75. Walk: `14_mcp_server.py`
- Three tools. 20 lines.

### 76. Run it
- `python 14_mcp_server.py`
- Show it hanging, waiting for an MCP client.

### 77. Plug into Claude Desktop (live demo if possible)
- Paste into claude_desktop_config.json.
- Restart. See the tools appear.

### 78. Plug into our agent
- Walk: `13_mcp_client.py`
- `langchain-mcp-adapters` fetches the tools.
- Agent doesn't know it's MCP. Doesn't care.

### 79. The "aha"
- Same server, used by Claude Desktop AND our Python agent.
- Write a tool once. Use it everywhere.

### 80. Ecosystem
- Filesystem, GitHub, Slack, Postgres, Playwright — MCP servers already exist.
- Browse: https://github.com/modelcontextprotocol/servers

### 81. Exercise
- Add a 4th tool to `14_mcp_server.py`.
- See it appear in the agent automatically.

---

## HOUR 11 — The Capstone (8 slides)

### 82. Meet Atlas
- GPT-4o brain.
- Own Python tools: weather, calculator, time.
- MCP server tools: notes + reminders.
- Memory via thread_id.
- Streaming output.

### 83. The file map
- `capstone/tools.py` — own tools.
- `capstone/mcp_server.py` — MCP server.
- `capstone/chatbot.py` — the glue.

### 84. Walk: `capstone/chatbot.py`
- Show how every previous module snaps in.

### 85. Live demo — show every capability
- Weather in Tokyo.
- 234 * 12.
- Save a note.
- List notes.
- "What's my name?" after telling it.
- Set a reminder.

### 86. Architecture diagram
- (Use the one from capstone/README.md)

### 87. What we shipped today
- A tool-using, memory-having, MCP-connected chatbot.
- In ~150 lines across 3 files.

### 88. Exercise
- Add one tool of your choice. Own tool or MCP tool.
- Share on the whiteboard.

### 89. Takeaway
- You can ship one of these in a weekend now.

---

## HOUR 12 — The no-code track (6 slides)

### 90. Why n8n
- Free + self-host.
- Native AI Agent node.
- Native MCP Client node.
- Same architecture as our Python bot.

### 91. The canvas
- Chat Trigger → AI Agent → Tools → Memory.
- (Screenshot or live demo.)

### 92. Build it live (15 min)
- Follow low_code/N8N_GUIDE.md.

### 93. The MCP moment in n8n
- Add MCP Client node.
- Point at `capstone/mcp_server.py`.
- Same server, no-code client.

### 94. When to code, when to no-code
- Code: fine control, embedding in apps.
- n8n: business workflows, non-engineer teammates.

### 95. Alternatives (30 sec each)
- Flowise — LLM chains.
- Dify — full bot product.
- LangFlow — visual LangChain.

---

## CLOSING (5 slides)

### 96. What you can do now
- Call GPT-4o.
- Give it tools.
- Give it memory.
- Give it knowledge (RAG).
- Connect it to MCP.
- Ship it with or without code.

### 97. The 7-day challenge
- Ship one agent that saves you 15 minutes a day.
- Examples: inbox triage. Note summarizer. Daily stand-up poster.

### 98. Where to go next
- LangGraph docs.
- modelcontextprotocol.io.
- n8n templates.

### 99. Thank you
- Your name. Contact. Link to the repo.

### 100. Q & A

---

## Appendix — Glossary cards (15 slides, one term each)

Use these as refresher slides or export as a cheat-sheet PDF. Each card = one slide.

- LLM · Token · Context window · Prompt · System/User/Assistant ·
- Tool · Agent · ReAct · Memory (short/long) · Embedding · Vector DB ·
- RAG · Framework · MCP · Low-code tool

Content for each card is in `WORKSHOP_GUIDE.md` → Glossary. Copy verbatim.
