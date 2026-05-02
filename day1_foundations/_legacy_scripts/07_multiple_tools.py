"""
Module 07 — Multiple tools with a dispatch dict.

What we're teaching:
  - Same pattern as module 06, but with 3 tools.
  - A simple dict maps tool names → Python functions. No classes needed.
  - The model picks the right tool on its own based on the description.

Run:
    python day1_foundations/07_multiple_tools.py
"""

import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# --- The tools (plain Python functions) ---
def get_weather(city: str) -> str:
    fake = {"Tokyo": "sunny, 24°C", "London": "rainy, 12°C", "Dubai": "hot, 38°C"}
    return fake.get(city, f"unknown weather for {city}")


def add_numbers(a: float, b: float) -> str:
    return f"{a} + {b} = {a + b}"


def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# Dispatch table — the cleanest way to route tool calls
TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "add_numbers": add_numbers,
    "get_current_time": get_current_time,
}


# --- JSON schemas the model sees ---
tools = [
    {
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
    },
    {
        "type": "function",
        "function": {
            "name": "add_numbers",
            "description": "Add two numbers together.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def run_once(user_question: str) -> str:
    messages = [{"role": "user", "content": user_question}]

    response = client.chat.completions.create(model="gpt-4o", messages=messages, tools=tools)
    msg = response.choices[0].message
    messages.append(msg)

    if not msg.tool_calls:
        return msg.content

    # Run every tool call, append each result
    for call in msg.tool_calls:
        fn = TOOL_FUNCTIONS[call.function.name]
        args = json.loads(call.function.arguments)
        result = fn(**args)
        print(f"  [called] {call.function.name}({args}) -> {result}")
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": str(result),
        })

    final = client.chat.completions.create(model="gpt-4o", messages=messages)
    return final.choices[0].message.content


# --- Try a bunch of questions and let the model pick tools ---
questions = [
    "What's the weather in Dubai?",
    "What's 234 plus 987?",
    "What time is it right now?",
    "Tell me the weather in London AND what 10 + 15 equals.",  # forces two calls
]

for q in questions:
    print(f"\nYou: {q}")
    print(f"Bot: {run_once(q)}")
