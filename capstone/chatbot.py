"""
Capstone — the final chatbot.

Everything from the bootcamp, in one file:

  ✓ GPT-4o as the brain
  ✓ Its own Python tools        (capstone/tools.py)
  ✓ MCP server tools            (capstone/mcp_server.py)
  ✓ Memory that persists        (LangGraph MemorySaver + thread_id)
  ✓ Streaming output
  ✓ Terminal chat loop

Run:
    python capstone/chatbot.py
    Type `quit` to exit.
"""

import asyncio
from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv

from tools import get_weather, calculate, get_current_time

load_dotenv()

MCP_SERVER_FILE = Path(__file__).parent / "mcp_server.py"

SYSTEM_PROMPT = """You are Atlas, a friendly personal assistant.

You have access to:
  - Weather, calculator, and time tools (your own).
  - A notes + reminders MCP server (save_note, list_notes, delete_note, set_reminder, list_reminders).

Rules:
  - Use tools whenever the user asks about weather, math, time, notes, or reminders. Don't guess.
  - Keep replies short and warm.
  - If the user asks something you can't do with your tools, say so honestly.
"""


async def build_agent():
    """Wire up the bot: own tools + MCP tools + memory."""
    # 1. Grab tools from our MCP server
    mcp_client = MultiServerMCPClient({
        "bootcamp": {
            "command": "python",
            "args": [str(MCP_SERVER_FILE)],
            "transport": "stdio",
        }
    })
    mcp_tools = await mcp_client.get_tools()

    # 2. Combine them with our own Python tools
    own_tools = [get_weather, calculate, get_current_time]
    all_tools = own_tools + mcp_tools

    print(f"→ Loaded {len(own_tools)} own tools + {len(mcp_tools)} MCP tools "
          f"= {len(all_tools)} total")

    # 3. Build the agent with persistent memory
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    agent = create_react_agent(
        llm,
        tools=all_tools,
        checkpointer=MemorySaver(),
        prompt=SYSTEM_PROMPT,
    )
    return agent


async def chat_loop():
    agent = await build_agent()
    config = {"configurable": {"thread_id": "capstone-user"}}

    print("\n" + "=" * 60)
    print("  Atlas is online. Ask me anything. Type 'quit' to exit.")
    print("=" * 60 + "\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break

        if user_input.lower() in {"quit", "exit", "q"}:
            break
        if not user_input:
            continue

        # Stream the response token-by-token as it's generated
        print("Atlas: ", end="", flush=True)
        async for event in agent.astream_events(
            {"messages": [{"role": "user", "content": user_input}]},
            config,
            version="v2",
        ):
            # on_chat_model_stream emits each token as the model generates it
            if event["event"] == "on_chat_model_stream":
                token = event["data"]["chunk"].content
                if token:
                    print(token, end="", flush=True)
            # When a tool is invoked, show a small breadcrumb
            elif event["event"] == "on_tool_start":
                tool_name = event.get("name", "tool")
                print(f"\n  [using {tool_name}...]", end="", flush=True)
            elif event["event"] == "on_tool_end":
                print(" done.", end="", flush=True)
        print("\n")

    print("Bye!")


if __name__ == "__main__":
    asyncio.run(chat_loop())
