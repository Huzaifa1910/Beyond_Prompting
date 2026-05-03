"""
Module 12 — Memory that survives between turns (and across restarts).

What we're teaching:
  - LangGraph's `checkpointer` persists state automatically, keyed by `thread_id`.
  - MemorySaver  = in-RAM (lost when the script ends).
  - SqliteSaver  = on-disk (survives restarts). Swap one line.
  - A "thread_id" is just a conversation ID. Use the user's id in a real app.

Run:
    python day2_advanced/12_memory_persistence.py
"""

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

load_dotenv()


@tool
def get_weather(city: str) -> str:
    """Get the weather for a city."""
    return f"{city}: sunny, 24°C"


# --- The important line: attach a checkpointer ---
checkpointer = MemorySaver()
# For production-grade persistence, use:
#   from langgraph.checkpoint.sqlite import SqliteSaver
#   checkpointer = SqliteSaver.from_conn_string("memory.db")

agent = create_react_agent(
    ChatOpenAI(model="gpt-4.1", temperature=0),
    tools=[get_weather],
    checkpointer=checkpointer,
)

# --- Conversation, turn by turn, same thread_id ---
config = {"configurable": {"thread_id": "user-alice"}}

def say(user_text: str) -> str:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_text}]},
        config,
    )
    return result["messages"][-1].content

print("Turn 0:", say("What's my name?"))
print("Turn 1:", say("Hi! My name is Alice and I live in Tokyo."))
print("Turn 2:", say("What's my name?"))
print("Turn 3:", say("What's the weather where I live?"))

# --- A DIFFERENT thread_id = a separate conversation ---
print("\n[switching to a fresh thread_id...]")
fresh_config = {"configurable": {"thread_id": "user-bob"}}
result = agent.invoke(
    {"messages": [{"role": "user", "content": "What's my name?"}]},
    fresh_config,
)
print("Turn 4 (new thread):", result["messages"][-1].content)
