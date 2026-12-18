from time import perf_counter

import requests

from src.config import Config


class OllamaClient:
    def __init__(self):
        self.url = (
            Config.OLLAMA_BASE_URL.rstrip("/")
            + "/api/chat"
        )

        self.model = Config.OLLAMA_MODEL
        self.session = requests.Session()

    def generate(
        self,
        system_prompt,
        user_prompt,
        response_format=None,
    ):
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
            "stream": False,
            "think": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.1,
                "num_predict": 2000,
                "num_ctx": 4096,
            },
        }

        if response_format is not None:
            payload["format"] = (
                response_format["json_schema"]["schema"]
            )

        start = perf_counter()

        response = self.session.post(
            self.url,
            json=payload,
            timeout=180,
        )

        latency = perf_counter() - start

        response.raise_for_status()

        result = response.json()

        input_tokens = result.get("prompt_eval_count", 0)
        output_tokens = result.get("eval_count", 0)

        return {
            "text": result["message"]["content"],
            "latency": round(latency, 4),
            "usage": {
                "prompt_tokens": input_tokens,
                "completion_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
            },
            "model": result.get("model", self.model),
            "finish_reason": result.get("done_reason"),
        }