"""
Module 09 — The same agent, in LangChain, in 20 lines.

What we're teaching:
  - The @tool decorator reads the docstring + type hints automatically.
  - create_tool_calling_agent + AgentExecutor handle the entire ReAct loop for you.
  - Compare this file side-by-side with 08_react_agent.py. Same behavior, no JSON schema.

Run:
    python day2_advanced/09_langchain_agent.py
"""

from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import AgentExecutor, create_tool_calling_agent
from dotenv import load_dotenv

load_dotenv()


# --- Tools. The docstring BECOMES the description the model sees. ---
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    fake = {"Tokyo": "sunny, 24°C", "London": "rainy, 12°C", "Dubai": "hot, 38°C",
            "Paris": "cloudy, 16°C"}
    return fake.get(city, f"unknown weather for {city}")


@tool
def add_numbers(a: float, b: float) -> str:
    """Add two numbers and return the result."""
    return str(a + b)


@tool
def get_current_time() -> str:
    """Get the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


tools = [get_weather, add_numbers, get_current_time]

# --- The agent ---
llm = ChatOpenAI(model="gpt-4o", temperature=0)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Use tools when you need fresh information."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),      # where the tool-call history lives
])

agent = create_tool_calling_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# --- Run ---
question = "What's the weather in Tokyo and Paris? Also what time is it?"
result = executor.invoke({"input": question})
print("\nFinal answer:", result["output"])
