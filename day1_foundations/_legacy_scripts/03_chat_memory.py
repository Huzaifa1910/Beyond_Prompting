"""
Module 03 — Conversation memory (the cheap way).

What we're teaching:
  - "Memory" in the simplest form is just: keep appending to the messages list.
  - Every turn, you send the ENTIRE history back to the model.
  - The model has zero memory of its own. It's stateless.
  - This only works until you hit the context window limit.

Run:
    python day1_foundations/03_chat_memory.py
    Type `quit` to exit.
"""

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

messages = [
    {"role": "system", "content": "You are a friendly tutor. Keep answers short and encouraging."}
]

print("Chat with GPT-4o. Type 'quit' to exit.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in {"quit", "exit", "q"}:
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(model="gpt-4o", messages=messages)
    reply = response.choices[0].message.content

    # IMPORTANT: append the assistant reply so next turn has context
    messages.append({"role": "assistant", "content": reply})

    print(f"Bot: {reply}\n")

print(f"\nConversation ended. Total messages in history: {len(messages)}")
