import json

from src.clients.ollama_client import OllamaClient
from src.extractor import NERExtractor


def main():
    client = OllamaClient()

    extractor = NERExtractor(client=client)

    text = (
        "Иван Петров работает в Сбере в Москве. "
        "Ранее Иван Петров работал в Омске."
    )

    result = extractor.extract(
        text=text,
        few_shot=True,
        structured=True,
    )

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()