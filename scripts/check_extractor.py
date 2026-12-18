import json

from src.extractor import NERExtractor


def main():
    extractor = NERExtractor()

    text = (
        "Иван Петров работает в Сбере в Москве. "
        "Ранее Иван Петров работал в Омске."
    )

    result = extractor.extract(
        text=text,
        few_shot=True,
    )

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()