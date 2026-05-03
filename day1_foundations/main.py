"""
Day 1 — Step 7: Project #1, Single-Agent Research Assistant.

Run from the day1_foundations/ directory:
    python main.py
or pass your own goal:
    python main.py "How many seconds in a fortnight, and what year was MCP introduced?"
"""

import sys

from agent import run_agent

DEFAULT_GOAL = (
    "Get the Current Date and based on that current time Research the 3 biggest trends in Agentic AI this year "
    "and summarise them in bullet points."
)


def main() -> None:
    goal = " ".join(sys.argv[1:]) or DEFAULT_GOAL
    print(f"\n=== Project #1 — Single-Agent Research Assistant ===")
    print(f"Goal: {goal}")
    answer = run_agent(goal)
    print("\n=== Final answer ===")
    print(answer)


if __name__ == "__main__":
    main()
