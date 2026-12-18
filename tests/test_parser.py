import json

import pytest
from pydantic import ValidationError

from src.parser import (
    clean_json_response,
    parse_ner_response,
)


VALID_JSON = json.dumps(
    {
        "entities": [
            {
                "text": "Иван Петров",
                "label": "PER",
            }
        ]
    },
    ensure_ascii=False,
)


def test_plain_json():
    result = parse_ner_response(VALID_JSON)

    assert len(result.entities) == 1
    assert result.entities[0].text == "Иван Петров"
    assert result.entities[0].label == "PER"


def test_markdown_json_fence():
    response = f"```json\n{VALID_JSON}\n```"

    assert clean_json_response(response) == VALID_JSON

    result = parse_ner_response(response)

    assert len(result.entities) == 1


def test_markdown_without_language():
    response = f"```\n{VALID_JSON}\n```"

    result = parse_ner_response(response)

    assert len(result.entities) == 1


def test_surrounding_whitespace():
    response = f"\n  {VALID_JSON}  \n"

    assert clean_json_response(response) == VALID_JSON


def test_empty_entities():
    result = parse_ner_response('{"entities": []}')

    assert result.entities == []


def test_invalid_json():
    response = '{"entities": ['

    with pytest.raises(json.JSONDecodeError):
        parse_ner_response(response)


def test_invalid_entity_label():
    response = json.dumps(
        {
            "entities": [
                {
                    "text": "Москва",
                    "label": "UNKNOWN",
                }
            ]
        },
        ensure_ascii=False,
    )

    with pytest.raises(ValidationError):
        parse_ner_response(response)


def test_missing_required_field():
    response = '{"entities": [{"text": "Москва"}]}'

    with pytest.raises(ValidationError):
        parse_ner_response(response)


def test_refusal_response():
    response = "Я не могу обработать этот документ."

    with pytest.raises(json.JSONDecodeError):
        parse_ner_response(response)


def test_wrong_root_type():
    response = '["Москва", "Россия"]'

    with pytest.raises(ValidationError):
        parse_ner_response(response)