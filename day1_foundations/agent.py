"""
Day 1 — Steps 1 & 6 from the slides.

Step 1 introduces `ask_llm()` — a single LLM call. This is pure GenAI:
one prompt in, one answer out. NOT YET AGENTIC.

Step 6 wraps a LOOP around that call to produce `run_agent()` — the ReAct
loop: Reason → Act → Observe, until the model is done. THIS is the agent.

Both functions live in this single file because the slides build them up
in the same agent.py over Hour 2.
"""

import json
import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

from executor import execute_tool
from memory import AgentMemory
from schemas import TOOL_SCHEMAS

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# print(f"API KEY STARTS WITH: {os.getenv('OPENAI_API_KEY')[:5]}…")
MODEL = "gpt-4.1"


# ---------------------------------------------------------------------------
# STEP 1 — The reasoning core: a single LLM call.
# ---------------------------------------------------------------------------
def ask_llm(prompt: str) -> str:
    """One prompt in, one answer out. The simplest possible LLM call."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# STEP 6 — The ReAct loop: Reason → Act → Observe, until done.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a careful research assistant. Based on the current date and time, research the user's question and answer concisely. "
    "Plan, call tools when useful, and answer concisely. "
    "If a tool returns an error, recover and try a different approach. "
    "Cite the tool you used in your final answer."
)


def run_agent(goal: str, max_steps: int = 8, verbose: bool = True) -> str:
    """Run the ReAct loop until the model gives a final answer (or we hit max_steps)."""
    memory = AgentMemory(SYSTEM_PROMPT)
    memory.add_user(goal)

    for step in range(1, max_steps + 1):
        if verbose:
            print(f"\n--- step {step} ---")
        print(memory.messages)
        response = client.chat.completions.create(
            model=MODEL,
            messages=memory.messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
        )
        message = response.choices[0].message
        memory.add_assistant(message)

        # No tool calls? The model is done.
        if not message.tool_calls:
            if verbose:
                print(f"final answer after {step} step(s)")
            return message.content or ""

        # Otherwise: run each requested tool and feed results back.
        for tool_call in message.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}

            if verbose:
                print(f"  → tool={name} args={args}")

            result = execute_tool(name, args)
            memory.add_tool_result(tool_call.id, result)

            if verbose:
                preview = (result[:120] + "…") if len(result) > 120 else result
                print(f"  ← {preview}")

    return "I ran out of steps before reaching a final answer. Please rephrase the goal."


# Quick smoke test when run directly: confirms Step 1 works.
if __name__ == "__main__":
    print(ask_llm("What is Agentic AI in one sentence?"))
