"""Pure conversation helpers for Ringmind (no external dependencies).

Kept separate from app.py so the logic can be unit-tested without
Flask, Twilio, or an Anthropic API key.
"""

GOODBYE_PHRASES = {"goodbye", "bye", "hang up", "stop", "that's all", "thank you bye"}

# Cap history so long calls don't grow token cost forever.
MAX_HISTORY_TURNS = 20


def is_goodbye(text: str) -> bool:
    """True if the caller clearly wants to end the call."""
    cleaned = text.strip().lower().strip(".! ")
    return cleaned in GOODBYE_PHRASES


def trim_history(history: list[dict], max_turns: int = MAX_HISTORY_TURNS) -> list[dict]:
    """Keep only the most recent turns (user+assistant pairs).

    The Anthropic API requires the first message to be from the user,
    so trimming always cuts at a user message boundary.
    """
    max_messages = max_turns * 2
    if len(history) <= max_messages:
        return history
    trimmed = history[-max_messages:]
    while trimmed and trimmed[0]["role"] != "user":
        trimmed = trimmed[1:]
    return trimmed
