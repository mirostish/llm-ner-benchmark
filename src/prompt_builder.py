from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT_DIR / "prompts"


def build_ner_prompts(text, few_shot=False):
    system_prompt = (
        PROMPTS_DIR / "ner_system.txt"
    ).read_text(encoding="utf-8")

    if few_shot:
        examples = (
            PROMPTS_DIR / "ner_few_shot.txt"
        ).read_text(encoding="utf-8")

        system_prompt += "\n\n" + examples

    user_prompt = (
        "Извлеки именованные сущности из текста.\n\n"
        "<document>\n"
        f"{text}\n"
        "</document>\n\n"
        "Верни только JSON."
    )

    return system_prompt, user_prompt

def build_legal_prompts(text, few_shot=True):
    system_prompt = (
        PROMPTS_DIR / "legal_system.txt"
    ).read_text(encoding="utf-8")

    if few_shot:
        examples = (
            PROMPTS_DIR / "legal_few_shot.txt"
        ).read_text(encoding="utf-8")

        system_prompt += "\n\n" + examples

    user_prompt = (
        "Извлеки реквизиты и условия документа.\n\n"
        "<document>\n"
        f"{text}\n"
        "</document>\n\n"
        "Верни только JSON."
    )

    return system_prompt, user_prompt