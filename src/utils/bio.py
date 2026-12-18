def bio_to_entities(text, tokens, offset=0):
    """Convert BIO annotations into character-level entities."""

    entities = []
    current_entity = None
    cursor = 0

    for token in tokens:
        start = text.find(token.text, cursor)

        if start == -1:
            raise ValueError(f"Token not found: {token.text}")

        end = start + len(token.text)
        cursor = end
        tag = token.tag

        if tag == "O":
            if current_entity is not None:
                entities.append(current_entity)
                current_entity = None

        elif tag.startswith("B-"):
            if current_entity is not None:
                entities.append(current_entity)

            current_entity = {
                "text": token.text,
                "label": tag[2:],
                "start": start + offset,
                "end": end + offset,
            }

        elif tag.startswith("I-"):
            if (
                current_entity is None
                or current_entity["label"] != tag[2:]
            ):
                raise ValueError(f"Invalid BIO sequence: {tag}")

            current_entity["end"] = end + offset
            current_entity["text"] = text[
                current_entity["start"] - offset:end
            ]

        else:
            raise ValueError(f"Unknown BIO tag: {tag}")

    if current_entity is not None:
        entities.append(current_entity)

    return entities