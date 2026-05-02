"""
Module 05 — Streaming responses.

What we're teaching:
  - `stream=True` gives you tokens as they're generated.
  - This is what makes ChatGPT feel instant even when the full answer takes 10s.
  - The shape is the same messages API, just iterated.

Run:
    python day1_foundations/05_streaming.py
"""

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

stream = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "Write a 4-line poem about a robot learning to cook."}
    ],
    stream=True,
)

print("Bot: ", end="", flush=True)
for chunk in stream:
    token = chunk.choices[0].delta.content
    if token:
        print(token, end="", flush=True)
print()   # newline at the end
