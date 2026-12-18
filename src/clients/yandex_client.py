from time import perf_counter

import requests

from src.config import Config


class YandexGPTClient:
    def __init__(self):
        if not Config.YANDEX_API_KEY:
            raise ValueError("YANDEX_API_KEY is missing")

        if not Config.YANDEX_FOLDER_ID:
            raise ValueError("YANDEX_FOLDER_ID is missing")

        self.url = Config.YANDEX_API_URL

        self.model = (
            f"gpt://{Config.YANDEX_FOLDER_ID}/"
            f"{Config.YANDEX_MODEL}"
        )

        self.headers = {
            "Authorization": f"Api-Key {Config.YANDEX_API_KEY}",
            "OpenAI-Project": Config.YANDEX_FOLDER_ID,
            "Content-Type": "application/json",
        }

        self.session = requests.Session()

    def generate(self, system_prompt, user_prompt, response_format=None,):
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "temperature": Config.YANDEX_TEMPERATURE,
            "max_tokens": Config.YANDEX_MAX_TOKENS,
            "stream": False,
        }

        if response_format is not None:
            payload["response_format"] = response_format

        start = perf_counter()

        response = self.session.post(
            url=self.url,
            headers=self.headers,
            json=payload,
            timeout=90,
        )

        latency = perf_counter() - start

        if not response.ok:
            print("Status code:", response.status_code)
            print("API error:", response.text.replace(
                Config.YANDEX_API_KEY, "[REDACTED]"
            ))
            
        response.raise_for_status()

        result = response.json()
        choice = result["choices"][0]

        return {
            "text": choice["message"]["content"],
            "latency": round(latency, 4),
            "usage": result.get("usage", {}),
            "model": result.get("model", self.model),
            "finish_reason": choice.get("finish_reason"),
        }