import os
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[1]

load_dotenv(ROOT_DIR / ".env")


class Config:
    YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
    YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
    YANDEX_MODEL = os.getenv(
        "YANDEX_MODEL", "yandexgpt-5.1"
    )

    YANDEX_TEMPERATURE = float(
        os.getenv("YANDEX_TEMPERATURE", "0.1")
    )

    YANDEX_MAX_TOKENS = int(
        os.getenv("YANDEX_MAX_TOKENS", "2000")
    )

    YANDEX_API_URL = (
        "https://ai.api.cloud.yandex.net/v1/chat/completions"
    )

    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL", "http://localhost:11434"
    )

    OLLAMA_MODEL = os.getenv(
        "OLLAMA_MODEL", "qwen3:8b"
    )

    RANDOM_STATE = int(os.getenv("RANDOM_STATE", "42"))