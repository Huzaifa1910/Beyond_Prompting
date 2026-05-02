"""
Module 02 — The system prompt.

What we're teaching:
  - The `system` role sets the AI's "job description" and personality.
  - Same user question, different system prompt → completely different answer.
  - This is 80% of prompt engineering in practice.

Run:
    python day1_foundations/02_system_prompt.py
"""

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


def ask(system_prompt: str, user_question: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question},
        ],
    )
    return response.choices[0].message.content


question = "What is a Large Language Model?"

print("\n--- As a kindergarten teacher ---")
print(ask("You are a kindergarten teacher. Explain everything using simple words a 5-year-old understands.",
          question))

print("\n--- As a grumpy professor ---")
print(ask("You are a grumpy, sarcastic professor who's been teaching this for 20 years. Keep it short.",
          question))

print("\n--- As a startup founder pitching to investors ---")
print(ask("You are a startup founder pitching to investors. Be punchy. Use 3 bullet points.",
          question))
