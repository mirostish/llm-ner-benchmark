import re


def align_entities(text, entities):
    """Align predicted entities with the original document."""

    aligned = []
    rejected = []
    cursor = 0

    for entity in entities:
        value = entity.text
        pattern = re.escape(value)

        if re.match(r"\w", value[0]):
            pattern = r"(?<!\w)" + pattern

        if re.match(r"\w", value[-1]):
            pattern += r"(?!\w)"

        matches = list(re.finditer(pattern, text))

        match = next(
            (m for m in matches if m.start() >= cursor),
            None,
        )

        if match is None:
            rejected.append({
                "text": value,
                "label": entity.label,
                "reason": (
                    "duplicate_or_out_of_order"
                    if matches
                    else "no_exact_match"
                ),
            })
            continue

        aligned.append({
            "text": value,
            "label": entity.label,
            "start": match.start(),
            "end": match.end(),
        })

        cursor = match.end()

    return aligned, rejected