# Legacy Day 2 scripts (numbered 09–14)

These are the **old** numbered teaching snippets from the v1 deck (`slides/_legacy/Prompt_to_Protocol_v1.pptx`). They are kept here as supplementary mini-examples covering LangChain, LangGraph, RAG, persistent memory, MCP client and MCP server.

The **canonical Day 2 project** for the current Beyond Prompting deck is `multi_agent.py` in the parent folder. Use that for the workshop.

| File | What it shows |
|---|---|
| `09_langchain_agent.py` | Same agent in LangChain with `@tool` decorators. |
| `10_langgraph_agent.py` | Two-line LangGraph version with `create_react_agent`. |
| `11_rag_basics.py` | Chroma + embeddings + retriever in 30 lines. |
| `12_memory_persistence.py` | `SqliteSaver` checkpointer with a `thread_id`. |
| `13_mcp_client.py` | Loading MCP server tools into a LangGraph agent. |
| `14_mcp_server.py` | Tiny FastMCP server exposing notes + reminders. |

If you want to wire RAG, persistent memory, or MCP into Project #2, these scripts are the recipe. None of them are imported by `multi_agent.py`.
