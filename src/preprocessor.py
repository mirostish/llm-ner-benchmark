def truncate_document(
    text: str,
    max_chars: int = 3500,
) -> tuple[str, bool]:
    """Limit document length without splitting words when possible."""

    if max_chars <= 0:
        raise ValueError("max_chars must be positive")

    if len(text) <= max_chars:
        return text, False

    truncated = text[:max_chars]

    # The truncation point is already a word boundary.
    if truncated[-1].isspace() or text[max_chars].isspace():
        return truncated.rstrip(), True

    # Find the last whitespace boundary.
    for index in range(len(truncated) - 1, -1, -1):
        if truncated[index].isspace():
            prefix = truncated[:index].rstrip()

            if prefix:
                return prefix, True

    # Fallback for text without a suitable word boundary.
    return truncated, True