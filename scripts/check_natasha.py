import json

from src.clients.natasha_client import NatashaClient


def main():
    client = NatashaClient()

    text = (
        "Иван Петров работает в Сбере в Москве. "
        "Ранее Иван Петров работал в Омске."
    )

    result = client.extract(text)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()