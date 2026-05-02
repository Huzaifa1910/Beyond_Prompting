"""
Capstone — the MCP server the final chatbot talks to.

What it exposes:
  - list_notes()       : read all saved notes
  - save_note(text)    : write a new note to disk
  - delete_note(index) : delete a note by its 1-based index
  - set_reminder(when, what) : stash a reminder string

Notes are persisted to `capstone/data/notes.json` so they survive restarts.

Run stand-alone:
    python capstone/mcp_server.py
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

DATA_DIR = Path(__file__).parent / "data"
NOTES_FILE = DATA_DIR / "notes.json"
REMINDERS_FILE = DATA_DIR / "reminders.json"


# --- Tiny JSON helpers (no DB, no ORM — keep it readable) ---
def _load(path: Path) -> list:
    if not path.exists():
        return []
    return json.loads(path.read_text())


def _save(path: Path, data: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))


# --- The MCP server ---
mcp = FastMCP("bootcamp-capstone")


@mcp.tool()
def list_notes() -> str:
    """List all saved notes. Returns a numbered list, or a friendly message if empty."""
    notes = _load(NOTES_FILE)
    if not notes:
        return "No notes saved yet."
    return "\n".join(f"{i + 1}. {n['text']}  (saved {n['saved_at']})"
                     for i, n in enumerate(notes))


@mcp.tool()
def save_note(text: str) -> str:
    """Save a new note. Returns a confirmation with the note's index."""
    notes = _load(NOTES_FILE)
    notes.append({"text": text, "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M")})
    _save(NOTES_FILE, notes)
    return f"Saved note #{len(notes)}: {text!r}"


@mcp.tool()
def delete_note(index: int) -> str:
    """Delete a note by its 1-based index. Returns the deleted note or an error."""
    notes = _load(NOTES_FILE)
    if index < 1 or index > len(notes):
        return f"No note at index {index}. You have {len(notes)} notes."
    removed = notes.pop(index - 1)
    _save(NOTES_FILE, notes)
    return f"Deleted: {removed['text']!r}"


@mcp.tool()
def set_reminder(when: str, what: str) -> str:
    """Set a reminder. `when` is a human-readable string (e.g. 'tomorrow 9am'), `what` is the task."""
    reminders = _load(REMINDERS_FILE)
    reminders.append({
        "when": when,
        "what": what,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    _save(REMINDERS_FILE, reminders)
    return f"Reminder set: {what!r} for {when!r}"


@mcp.tool()
def list_reminders() -> str:
    """Show all pending reminders."""
    reminders = _load(REMINDERS_FILE)
    if not reminders:
        return "No reminders set."
    return "\n".join(f"{i + 1}. {r['what']}  — when: {r['when']}"
                     for i, r in enumerate(reminders))


if __name__ == "__main__":
    mcp.run()
