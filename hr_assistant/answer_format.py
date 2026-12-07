"""Helpers for formatting HR assistant responses."""


def truncate_answer(answer: str, max_length: int = 2000) -> str:
    """Truncate a response while preserving complete words when possible."""
    if not isinstance(answer, str):
        raise TypeError("answer must be a string")
    if max_length < 0:
        raise ValueError("max_length cannot be negative")
    if len(answer) <= max_length:
        return answer
    if max_length == 0:
        return ""

    ellipsis = "..." if max_length >= 3 else "." * max_length
    available = max_length - len(ellipsis)
    if available == 0:
        return ellipsis

    prefix = answer[:available].rstrip()
    last_space = prefix.rfind(" ")
    if last_space > 0:
        prefix = prefix[:last_space]

    return f"{prefix}{ellipsis}"
