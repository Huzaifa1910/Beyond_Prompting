"""
Module 13 — Connecting our agent to an MCP server.

What we're teaching:
  - An MCP server exposes tools over a standard protocol.
  - We use `langchain-mcp-adapters` to pull those tools INTO our agent automatically.
  - The tools behave like any other LangChain tool — the agent doesn't care they came from MCP.

Setup:
  This script connects to the MCP server defined in `day2_advanced/14_mcp_server.py`.
  It starts that server as a subprocess (stdio transport), so you don't need to run it separately.

Run:
    python day2_advanced/13_mcp_client.py
"""

import asyncio
from pathlib import Path
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv

load_dotenv()

SERVER_FILE = Path(__file__).parent / "14_mcp_server.py"


async def main() -> None:
    # --- Point the MCP client at our server (stdio = subprocess) ---
    client = MultiServerMCPClient({
        "bootcamp": {
            "command": "python",
            "args": [str(SERVER_FILE)],
            "transport": "stdio",
        }
    })

    # --- Pull the server's tools as LangChain tools ---
    tools = await client.get_tools()
    print(f"Loaded {len(tools)} tools from MCP server:")
    for t in tools:
        print(f"  - {t.name}: {t.description}")

    # --- Hand them to the agent, exactly like any other tool ---
    agent = create_react_agent(ChatOpenAI(model="gpt-4o", temperature=0), tools=tools)

    question = "Please add 17 and 25, then greet someone named Huzaifa."
    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": question}]
    })

    print(f"\nYou: {question}")
    print(f"Bot: {result['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())
