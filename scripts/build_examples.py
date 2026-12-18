import json
from pathlib import Path

from src.prompt_builder import (
    build_ner_prompts,
    build_legal_prompts,
)

from src.schemas import NER_JSON_SCHEMA


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT_DIR / "data" / "legal" / "documents.json"
)

REPORT_PATH = (
    ROOT_DIR / "reports" / "legal_results_v2.json"
)

REPORTS_DIR = ROOT_DIR / "reports"

EXAMPLES_PATH = (
    REPORTS_DIR / "extraction_examples.md"
)

PROMPTS_PATH = (
    REPORTS_DIR / "prompt_examples.md"
)


def load_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def format_json(data):
    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
    )


def build_extraction_examples(documents, report):
    lines = [
        "# Legal Information Extraction Examples",
        "",
        "Actual YandexGPT responses generated",
        "during the legal extraction experiment.",
        "",
        "All source documents are synthetic.",
        "",
    ]

    for result in report["results"]:
        doc_id = result["id"]
        document = documents[doc_id]

        lines.extend([
            f"## {doc_id}: {document['type']}",
            "",
            "### Source Document",
            "",
            "```text",
            document["text"],
            "```",
            "",
            "### Generated JSON",
            "",
            "```json",
            format_json(result["prediction"]),
            "```",
            "",
            "### Reference JSON",
            "",
            "```json",
            format_json(document["ground_truth"]),
            "```",
            "",
            "### Evaluation Results",
            "",
            (
                "- Strict Exact Match: "
                f"{result['exact_match']}"
            ),
            (
                "- Semantic Exact Match: "
                f"{result['semantic_exact_match']}"
            ),
            (
                "- JSON Validity: "
                f"{result['json_valid']}"
            ),
            (
                "- Schema Validity: "
                f"{result['schema_valid']}"
            ),
            (
                "- Truncated: "
                f"{result['truncated']}"
            ),
            "",
        ])

        if result["mismatches"]:
            lines.extend([
                "### Mismatches",
                "",
                "```json",
                format_json(result["mismatches"]),
                "```",
                "",
            ])

        lines.extend(["---", ""])

    EXAMPLES_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(f"Saved: {EXAMPLES_PATH}")


def append_prompt_section(
    lines,
    title,
    system_prompt,
    user_prompt,
):
    lines.extend([
        f"## {title}",
        "",
        "### System Prompt",
        "",
        "````text",
        system_prompt,
        "````",
        "",
        "### User Prompt",
        "",
        "````text",
        user_prompt,
        "````",
        "",
        "---",
        "",
    ])


def build_prompt_examples(documents):
    lines = [
        "# Prompt Engineering Examples",
        "",
        "Prompts are generated using the original",
        "prompt builder employed by the pipeline.",
        "",
        "The Russian prompt text is preserved",
        "without translation to maintain reproducibility.",
        "",
        "The NER input below is an illustrative",
        "synthetic sentence, while the legal input",
        "comes from the evaluated legal dataset.",
        "",
    ]

    ner_text = (
        "Иван Петров работает в Сбере в Москве."
    )

    legal_text = documents["legal_001"]["text"]

    system_prompt, user_prompt = build_ner_prompts(
        ner_text,
        few_shot=False,
    )

    append_prompt_section(
        lines,
        "NER: Zero-shot",
        system_prompt,
        user_prompt,
    )

    system_prompt, user_prompt = build_ner_prompts(
        ner_text,
        few_shot=True,
    )

    append_prompt_section(
        lines,
        "NER: Few-shot",
        system_prompt,
        user_prompt,
    )

    lines.extend([
        "## NER: Structured Output",
        "",
        "The structured configuration uses the",
        "few-shot prompts with the following",
        "JSON Schema response format.",
        "",
        "```json",
        format_json({
            "type": "json_schema",
            "json_schema": NER_JSON_SCHEMA,
        }),
        "```",
        "",
        "---",
        "",
    ])

    system_prompt, user_prompt = build_legal_prompts(
        legal_text,
        few_shot=True,
    )

    append_prompt_section(
        lines,
        "Legal Information Extraction: Few-shot",
        system_prompt,
        user_prompt,
    )

    PROMPTS_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(f"Saved: {PROMPTS_PATH}")


def main():
    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    documents = {
        doc["id"]: doc
        for doc in load_json(DATA_PATH)
    }

    report = load_json(REPORT_PATH)

    build_extraction_examples(
        documents,
        report,
    )

    build_prompt_examples(documents)

    print(
        "Documentation generation completed."
    )


if __name__ == "__main__":
    main()