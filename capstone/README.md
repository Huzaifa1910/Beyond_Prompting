# Capstone — "Atlas" the Chatbot

The final project of the bootcamp. Everything you learned, in three files:

| File | Role |
|---|---|
| `tools.py` | Atlas's **own** Python tools (weather, calculator, time). |
| `mcp_server.py` | A standalone **MCP server** exposing notes + reminders. |
| `chatbot.py` | The main chat loop — GPT-4o + own tools + MCP + memory + streaming. |

## Run it

From the repo root, with your venv active and `.env` filled in:

```bash
python capstone/chatbot.py
```

You'll see:

```
→ Loaded 3 own tools + 5 MCP tools = 8 total
============================================================
  Atlas is online. Ask me anything. Type 'quit' to exit.
============================================================

You:
```

## Try these prompts to show every capability

```
What's the weather in Tokyo?                 ← own tool: get_weather
What's 234 * 12 + 19?                        ← own tool: calculate
What time is it?                             ← own tool: get_current_time
Save a note: "Call mom tomorrow at 9am"      ← MCP: save_note
What notes do I have?                        ← MCP: list_notes
Remind me to buy groceries on Saturday       ← MCP: set_reminder
Show all my reminders                        ← MCP: list_reminders
My name is Huzaifa.                          ← memory
What's my name?                              ← memory (recalls previous turn)
Delete note 1                                ← MCP: delete_note
```

## How the pieces connect

```
                              ┌─────────────────────────────┐
                              │   GPT-4o (the brain)        │
                              └─────────────┬───────────────┘
                                            │
                             ┌──────────────┴──────────────┐
                             │   LangGraph ReAct agent     │
                             │   + MemorySaver             │
                             └──────────────┬──────────────┘
                                            │
                    ┌───────────────────────┼────────────────────────┐
                    │                       │                        │
        ┌───────────▼──────────┐  ┌─────────▼───────────┐  ┌─────────▼──────────┐
        │  Own tools           │  │  MCP server tools   │  │  Conversation      │
        │  (tools.py)          │  │  (via mcp_server.py)│  │  memory (thread)   │
        │                      │  │                     │  │                    │
        │  • get_weather       │  │  • save_note        │  │  per thread_id     │
        │  • calculate         │  │  • list_notes       │  │                    │
        │  • get_current_time  │  │  • delete_note      │  │                    │
        │                      │  │  • set_reminder     │  │                    │
        │                      │  │  • list_reminders   │  │                    │
        └──────────────────────┘  └─────────────────────┘  └────────────────────┘
```

The MCP server starts automatically as a child process via stdio transport — you don't run it yourself.

## Bonus: plug the same MCP server into Claude Desktop

`mcp_server.py` is just a regular MCP server. To also use it from Claude Desktop, add this to your Claude Desktop config:

```json
{
  "mcpServers": {
    "bootcamp-capstone": {
      "command": "python",
      "args": ["/absolute/path/to/bootcamp/capstone/mcp_server.py"]
    }
  }
}
```

**This is the whole point of MCP**: the same server works with your code agent, Claude Desktop, Cursor, or any future client — with zero changes.
