"""
Capstone — the chatbot's OWN tools (not from MCP).

These are Python functions the bot can call directly.
Kept deliberately simple so the audience can see every line.
"""

from datetime import datetime
from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city. Use this whenever the user asks about weather."""
    # Fake data. In production you'd call a real weather API here.
    fake = {
        "tokyo":    "sunny, 24°C, light breeze",
        "london":   "rainy, 12°C, overcast",
        "dubai":    "hot and clear, 38°C",
        "paris":    "cloudy, 16°C, chance of rain",
        "new york": "windy, 18°C, partly cloudy",
        "karachi":  "humid, 32°C, sunny",
        "lahore":   "warm, 29°C, clear skies",
    }
    return fake.get(city.lower(), f"Sorry, I don't have weather data for {city}.")


@tool
def calculate(expression: str) -> str:
    """Evaluate a basic math expression (e.g. '2 + 3 * 4'). Only digits and + - * / ( ) . are allowed."""
    allowed = set("0123456789+-*/(). ")
    if not all(ch in allowed for ch in expression):
        return "Error: expression contains disallowed characters."
    try:
        # Safe because we validated the character set above
        result = eval(expression, {"__builtins__": {}}, {})
        return f"{expression} = {result}"
    except Exception as e:
        return f"Error: {e}"


@tool
def get_current_time() -> str:
    """Return the current date and time. Use this whenever the user asks about time or today's date."""
    return datetime.now().strftime("%A, %d %B %Y — %H:%M")
