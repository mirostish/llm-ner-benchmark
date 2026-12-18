import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT_DIR / "data" / "legal" / "documents.json"
)

REPORT_PATH = (
    ROOT_DIR / "reports" / "legal_results_v2.json"
)

OUTPUT_PATH = (
    ROOT_DIR / "reports" / "extraction_examples.md"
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


def main():
    documents = {
        doc["id"]: doc
        for doc in load_json(DATA_PATH)
    }

    report = load_json(REPORT_PATH)

    lines = [
        "# Примеры извлечения юридических данных",
        "",
        "Примеры сформированы автоматически",
        "из сохранённых результатов YandexGPT.",
        "",
        "Все исходные договоры являются синтетическими.",
        "",
    ]

    for result in report["results"]:
        doc_id = result["id"]
        document = documents[doc_id]

        lines.extend([
            f"## {doc_id}: {document['type']}",
            "",
            "### Исходный текст",
            "",
            "```text",
            document["text"],
            "```",
            "",
            "### Полученный JSON",
            "",
            "```json",
            format_json(result["prediction"]),
            "```",
            "",
            "### Эталонный JSON",
            "",
            "```json",
            format_json(document["ground_truth"]),
            "```",
            "",
            "### Результаты проверки",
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
                "### Расхождения",
                "",
                "```json",
                format_json(result["mismatches"]),
                "```",
                "",
            ])

        lines.extend(["---", ""])

    OUTPUT_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(
        f"Generated examples: "
        f"{len(report['results'])}"
    )

    print(f"Saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()