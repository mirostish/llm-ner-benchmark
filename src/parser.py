import json
import re

from src.schemas import NERResponse


def clean_json_response(response: str) -> str:
    """Remove surrounding Markdown code fences."""

    response = response.strip()

    match = re.fullmatch(
        r"```(?:json)?\s*(.*?)\s*```",
        response,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if match:
        response = match.group(1)

    return response.strip()


def parse_ner_response(response: str) -> NERResponse:
    """Parse and validate a model response."""

    cleaned = clean_json_response(response)

    data = json.loads(cleaned)

    return NERResponse.model_validate(data)