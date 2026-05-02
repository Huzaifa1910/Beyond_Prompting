"""
Module 08 — The ReAct loop (an agent, by hand).

What we're teaching:
  - An "agent" is just: keep calling the model in a loop, running tools each time,
    until the model stops asking for tools.
  - This is the ENTIRE idea behind LangChain, LangGraph, CrewAI, AutoGen.
  - Everything else is a dressed-up version of the loop below.

Run:
    python day1_foundations/08_react_agent.py
"""

import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# --- Tools (same three as module 07) ---
def get_weather(city: str) -> str:
    fake = {"Tokyo": "sunny, 24°C", "London": "rainy, 12°C", "Dubai": "hot, 38°C",
            "Paris": "cloudy, 16°C", "New York": "windy, 18°C"}
    return fake.get(city, f"unknown weather for {city}")


def add_numbers(a: float, b: float) -> str:
    return str(a + b)


def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "add_numbers": add_numbers,
    "get_current_time": get_current_time,
}


tools = [
    {"type": "function", "function": {
        "name": "get_weather",
        "description": "Get current weather for a city.",
        "parameters": {"type": "object",
                       "properties": {"city": {"type": "string"}},
                       "required": ["city"]}}},
    {"type": "function", "function": {
        "name": "add_numbers",
        "description": "Add two numbers.",
        "parameters": {"type": "object",
                       "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
                       "required": ["a", "b"]}}},
    {"type": "function", "function": {
        "name": "get_current_time",
        "description": "Get current date and time.",
        "parameters": {"type": "object", "properties": {}}}},
]


# --- THE LOOP. This is the whole idea of an agent. ---
def run_agent(user_question: str, max_steps: int = 6) -> str:
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Use tools when needed."},
        {"role": "user", "content": user_question},
    ]

    for step in range(max_steps):
        response = client.chat.completions.create(
            model="gpt-4o", messages=messages, tools=tools
        )
        msg = response.choices[0].message
        messages.append(msg)

        # If the model didn't ask for any tools, we're done
        if not msg.tool_calls:
            print(f"  [step {step + 1}] model gave final answer")
            return msg.content

        # Otherwise, run every tool it requested
        for call in msg.tool_calls:
            fn = TOOL_FUNCTIONS[call.function.name]
            args = json.loads(call.function.arguments)
            result = fn(**args)
            print(f"  [step {step + 1}] {call.function.name}({args}) -> {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })

    return "Agent hit max_steps without finishing."


# --- Try a question that forces multiple tool calls in sequence ---
question = (
    "What's the weather in Tokyo and in Paris? "
    "Also, add together the numbers in the temperatures you see. "
    "Then tell me the current time."
)

print(f"You: {question}\n")
print("Bot:", run_agent(question))
