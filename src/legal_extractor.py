import json

from pydantic import ValidationError

from src.clients.yandex_client import YandexGPTClient
from src.prompt_builder import build_legal_prompts
from src.parser import clean_json_response
from src.preprocessor import truncate_document
from src.schemas import LegalResponse


class LegalExtractor:
    def __init__(self, client=None):
        self.client = (
            client if client is not None
            else YandexGPTClient()
        )

    def extract(self, text, few_shot=True, max_chars=3500):
        text, truncated = truncate_document(
            text,
            max_chars=max_chars,
        )

        system_prompt, user_prompt = build_legal_prompts(
            text,
            few_shot=few_shot,
        )

        result = self.client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        output = {
            "prediction": None,
            "truncated": truncated,
            "raw_json_valid": False,
            "json_valid": False,
            "schema_valid": False,
            "latency": result["latency"],
            "usage": result["usage"],
            "finish_reason": result["finish_reason"],
            "raw_response": result["text"],
            "error": None,
        }

        try:
            json.loads(result["text"])
            output["raw_json_valid"] = True
        except json.JSONDecodeError:
            pass

        try:
            cleaned = clean_json_response(result["text"])
            data = json.loads(cleaned)

            output["json_valid"] = True

            validated = LegalResponse.model_validate(data)

            output["schema_valid"] = True
            output["prediction"] = validated.model_dump()

        except (json.JSONDecodeError, ValidationError) as error:
            output["error"] = str(error)

        return output