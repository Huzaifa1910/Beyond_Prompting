"""
Module 10 — The same agent, in LangGraph, in 2 lines.

What we're teaching:
  - LangGraph's `create_react_agent` is a prebuilt ReAct loop.
  - It's the recommended primitive for building agents in 2026.
  - Returns a "graph" you can .invoke() or .stream().

Run:
    python day2_advanced/10_langgraph_agent.py
"""

from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent # ReAct Re (reasoning) Act (tool-calling)
from dotenv import load_dotenv

load_dotenv()


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    fake = {"Tokyo": "sunny, 24°C", "London": "rainy, 12°C", "Dubai": "hot, 38°C"}
    return fake.get(city, f"unknown weather for {city}")


@tool
def add_numbers(a: float, b: float) -> str:
    """Add two numbers."""
    return str(a + b)


@tool
def get_current_time() -> str:
    """Get the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# THIS IS THE WHOLE AGENT. Two lines.
llm = ChatOpenAI(model="gpt-4o", temperature=0)
agent = create_react_agent(llm, tools=[get_weather, add_numbers, get_current_time])

messages = [
    {"role": "user", "content": "What's the weather in Tokyo? Also what's 123 + 456?"}
]
# --- Invoke it ---
result = agent.invoke({
    "messages": messages
})

# The result contains the full message trail — print the final one
for m in result["messages"]:
    print(f"[{m.type}] {m.content[:200]}")

print("\nFinal answer:", result["messages"][-1].content)
