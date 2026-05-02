"""
Day 1 — Step 5: working memory.

Memory in the simplest form is just a list of messages following the
OpenAI chat format. Four roles:
  - system   : the agent's job description (set once, at construction).
  - user     : the goal + any follow-ups.
  - assistant: what the LLM said (including any tool_calls it requested).
  - tool     : what a tool returned, tied back to its tool_call_id.

This is WORKING memory — alive for the duration of one run_agent() call.
Long-term memory (vector DB, SQL) is a Day-2 topic.
"""

from typing import Any


class AgentMemory:
    def __init__(self, system_prompt: str) -> None:
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": system_prompt}
        ]

    def add_user(self, text: str) -> None:
        self.messages.append({"role": "user", "content": text})

    def add_assistant(self, message: Any) -> None:
        """
        `message` is the OpenAI ChatCompletionMessage object. We round-trip it
        as a dict so the messages list stays JSON-serializable.
        """
        entry: dict[str, Any] = {"role": "assistant", "content": message.content}
        if getattr(message, "tool_calls", None):
            entry["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in message.tool_calls
            ]
        self.messages.append(entry)

    def add_tool_result(self, tool_call_id: str, result: str) -> None:
        self.messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call_id,
                "content": result,
            }
        )

    def __len__(self) -> int:
        return len(self.messages)
