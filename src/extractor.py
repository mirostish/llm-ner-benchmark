import json

from pydantic import ValidationError

from src.clients.yandex_client import YandexGPTClient
from src.prompt_builder import build_ner_prompts
from src.parser import parse_ner_response
from src.utils.spans import align_entities


class NERExtractor:
    def __init__(self, client=None):
        self.client = (
            client if client is not None
            else YandexGPTClient()
        )

    def extract(self, text, few_shot=False):
        system_prompt, user_prompt = build_ner_prompts(
            text=text,
            few_shot=few_shot,
        )

        result = self.client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        raw_response = result["text"]

        output = {
            "strategy": "few-shot" if few_shot else "zero-shot",
            "entities": [],
            "rejected_entities": [],
            "raw_json_valid": False,
            "json_valid": False,
            "schema_valid": False,
            "latency": result["latency"],
            "usage": result["usage"],
            "model": result["model"],
            "finish_reason": result["finish_reason"],
            "raw_response": raw_response,
            "error": None,
        }

        try:
            json.loads(raw_response)
            output["raw_json_valid"] = True

        except json.JSONDecodeError:
            pass

        try:
            parsed = parse_ner_response(raw_response)

            output["json_valid"] = True
            output["schema_valid"] = True

            aligned, rejected = align_entities(
                text,
                parsed.entities,
            )

            output["entities"] = aligned
            output["rejected_entities"] = rejected

        except json.JSONDecodeError as error:
            output["error"] = str(error)

        except ValidationError as error:
            output["json_valid"] = True
            output["error"] = str(error)

        return output