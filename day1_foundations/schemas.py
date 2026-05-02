"""
Day 1 — Step 3: tool schemas.

The schema IS the contract. The LLM never reads your Python — it only sees
this JSON. Write descriptions like docstrings.

Three required fields per tool:
  - name: MUST match the function name in tools.py (we look it up by string).
  - description: the LLM's "man page" entry.
  - parameters: standard JSON Schema.
"""

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Return the current local time as an ISO-8601 string. Use when the user asks for the time, today's date, or anything time-anchored.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for current information. Use whenever the answer depends on facts the model may not know or that may be out of date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query, in plain English.",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a basic arithmetic expression like '2+3*4' or '(120/8)*1.07'. Use for any math the user asks for — never do mental arithmetic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The arithmetic expression. Digits and + - * / ( ) . % only.",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]
