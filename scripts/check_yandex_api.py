import json

from src.clients.yandex_client import YandexGPTClient


def main():
    client = YandexGPTClient()

    system_prompt = (
        "Ты эксперт по извлечению именованных сущностей. "
        "Извлекай только факты из исходного текста. "
        "Не выдумывай информацию. "
        "Возвращай только валидный JSON."
    )

    user_prompt = """
Извлеки именованные сущности следующих типов:

- PER — персоны.
- ORG — организации.
- LOC — географические объекты.

Текст:
Иван Петров работает в Сбере в Москве.

Формат ответа:
{
    "entities": [
        {"text": "...", "label": "..."}
    ]
}
"""

    result = client.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
    )

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()