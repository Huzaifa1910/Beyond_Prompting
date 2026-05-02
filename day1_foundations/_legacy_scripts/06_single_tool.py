"""
Module 06 — Giving the AI a tool (the "aha" moment).

What we're teaching:
  - LLMs can't DO things. They only output text.
  - A "tool" is just a Python function you describe to the model in JSON.
  - The model says "I'd like to call get_weather(city='Tokyo')" — it does NOT run the function.
  - YOUR code runs the function and sends the result back.
  - Then the model uses that result to write the final answer.

Run:
    python day1_foundations/06_single_tool.py
"""

import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# --- Step 1: a plain Python function. No AI involved yet. ---
def get_weather(city: str) -> str:
    # In real life you'd hit an API. Faking it keeps the demo simple.
    fake_data = {"Tokyo": "sunny, 24°C", "London": "rainy, 12°C", "Dubai": "hot, 38°C"}
    return fake_data.get(city, f"unknown weather for {city}")


# --- Step 2: describe the function to the model in JSON. ---
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "The city name, e.g. Tokyo"}
                },
                "required": ["city"],
            },
        },
    }
]


# --- Step 3: first call — the model decides to use the tool. ---
messages = [{"role": "user", "content": "What's the weather in Tokyo right now?"}]

response = client.chat.completions.create(
    model="gpt-4o",
    messages=messages,
    tools=tools,
)
assistant_msg = response.choices[0].message
messages.append(assistant_msg)

# --- Step 4: run the tool ourselves and send the result back. ---
if assistant_msg.tool_calls:
    for call in assistant_msg.tool_calls:
        args = json.loads(call.function.arguments)
        print(f"[model wants to call]  {call.function.name}({args})")
        result = get_weather(**args)
        print(f"[tool result]          {result}\n")

        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": result,
        })

    # --- Step 5: second call — the model writes the final answer using the tool result. ---
    final = client.chat.completions.create(model="gpt-4o", messages=messages)
    print("Bot:", final.choices[0].message.content)
else:
    # Model decided no tool was needed
    print("Bot:", assistant_msg.content)
