"""
Module 14 — Your own MCP server.

What we're teaching:
  - FastMCP + @mcp.tool() is the easiest way to build an MCP server.
  - Same `@tool`-style decorator you saw in LangChain — knowledge transfers.
  - Once this is running, it can be used by Claude Desktop, Cursor, your LangGraph agent,
    or any MCP-compatible client — WITHOUT changing any code here.

Run as a stand-alone server (for Claude Desktop / Cursor config):
    python day2_advanced/14_mcp_server.py

Run from module 13 (client will spawn it automatically): no action needed.
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bootcamp-server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers and return the result."""
    return a + b


@mcp.tool()
def greet(name: str) -> str:
    """Return a friendly greeting for the given name."""
    return f"Hello, {name}! Welcome to the Prompt-to-Protocol bootcamp."


@mcp.tool()
def word_count(text: str) -> int:
    """Count the number of words in a piece of text."""
    return len(text.split())


if __name__ == "__main__":
    # stdio transport — the default for MCP servers
    mcp.run()
