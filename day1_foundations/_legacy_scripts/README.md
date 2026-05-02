# Legacy Day 1 scripts (numbered 01–08)

These are the **old** numbered teaching snippets from the v1 deck (`slides/_legacy/Prompt_to_Protocol_v1.pptx`). They are kept here as supplementary mini-examples for anyone who wants to walk the original 21-slide path.

The **canonical Day 1 project** for the current Beyond Prompting deck lives in the parent folder (`agent.py`, `tools.py`, `schemas.py`, `executor.py`, `memory.py`, `main.py`). Use those for the workshop.

| File | What it shows |
|---|---|
| `01_hello_gpt4o.py` | Five-line first call to GPT-4o. |
| `02_system_prompt.py` | Same call with a system prompt. |
| `03_chat_memory.py` | Append messages list to keep state. |
| `04_structured_output.py` | Pydantic `parse()` returns typed objects. |
| `05_streaming.py` | `stream=True` for token-by-token output. |
| `06_single_tool.py` | One tool, the 5-step "tool dance". |
| `07_multiple_tools.py` | Three tools, dict registry. |
| `08_react_agent.py` | Hand-written ReAct loop (precursor to `agent.py`). |

These will run only if you `cd` into this folder so the imports match the legacy paths. They are not wired into the current `main.py` flow.
