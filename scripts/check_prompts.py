import json

from src.clients.yandex_client import YandexGPTClient
from src.prompt_builder import build_ner_prompts
from src.parser import parse_ner_response


def main():
    client = YandexGPTClient()

    text = "Иван Петров работает в Сбере в Москве."

    for few_shot in (False, True):
        strategy = "few-shot" if few_shot else "zero-shot"

        print(f"\nStrategy: {strategy}")

        system_prompt, user_prompt = build_ner_prompts(
            text=text,
            few_shot=few_shot,
        )

        result = client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        print("Raw response:", result["text"])

        parsed = parse_ner_response(result["text"])

        print("Parsed response:")
        print(
            json.dumps(
                parsed.model_dump(),
                ensure_ascii=False,
                indent=2,
            )
        )

        print("Latency:", result["latency"])
        print("Usage:", result["usage"])

        for entity in parsed.entities:
            print(
                entity.text,
                entity.label,
                "Found in source:", entity.text in text,
            )


if __name__ == "__main__":
    main()