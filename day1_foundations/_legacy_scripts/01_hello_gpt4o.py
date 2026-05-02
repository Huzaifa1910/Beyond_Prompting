"""
Module 01 — Your first call to GPT-4o.

What we're teaching:
  - The OpenAI SDK. That's it. No frameworks yet.
  - `messages` is just a list of dicts.
  - The response you care about is response.choices[0].message.content.

Run:
    python day1_foundations/01_hello_gpt4o.py
"""

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()                     # reads OPENAI_API_KEY from .env
client = OpenAI()                 # uses the env var automatically

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "Explain what an AI agent is, like I'm 5. Two sentences."}
    ],
)

print(response.choices[0].message.content)
