def truncate_document(text: str, max_chars: int = 3500):
    """Limit document length without splitting the final word."""

    if max_chars <= 0:
        raise ValueError("max_chars must be positive")

    if len(text) <= max_chars:
        return text, False

    truncated = text[:max_chars]

    boundary = max(
        truncated.rfind(" "),
        truncated.rfind("\n"),
    )

    if boundary > 0:
        truncated = truncated[:boundary]

    return truncated, True