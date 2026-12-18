import json
from collections import Counter
from pathlib import Path
from statistics import mean

from src.legal_extractor import LegalExtractor


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT_DIR / "data" / "legal" / "documents.json"
)

REPORT_PATH = (
    ROOT_DIR / "reports" / "legal_results.json"
)

FIELDS = [
    "parties",
    "signing_date",
    "valid_until",
    "amounts",
    "deadlines",
]


def main():
    with DATA_PATH.open(encoding="utf-8") as file:
        documents = json.load(file)

    extractor = LegalExtractor()

    results = []
    field_hits = Counter()
    missing_fields = 0
    correct_missing_fields = 0
    hallucinated_fields = 0

    for document in documents:
        print(f"Processing {document['id']}...")

        result = extractor.extract(
            document["text"],
            few_shot=True,
        )

        prediction = result["prediction"]
        ground_truth = document["ground_truth"]

        mismatches = []

        for field in FIELDS:
            expected = ground_truth[field]

            actual = (
                prediction.get(field)
                if prediction is not None
                else None
            )

            correct = (
                prediction is not None
                and actual == expected
            )

            field_hits[field] += int(correct)

            if not correct:
                mismatches.append({
                    "field": field,
                    "expected": expected,
                    "actual": actual,
                })

            if expected is None:
                missing_fields += 1
                correct_missing_fields += int(correct)

                if actual is not None:
                    hallucinated_fields += 1

        exact_match = (
            prediction is not None
            and prediction == ground_truth
        )

        results.append({
            "id": document["id"],
            "type": document["type"],
            "exact_match": exact_match,
            "mismatches": mismatches,
            **result,
        })

    total = len(results)

    metrics = {
        "documents": total,
        "document_exact_match": (
            sum(r["exact_match"] for r in results) / total
        ),
        "field_exact_match": (
            sum(field_hits.values()) / (total * len(FIELDS))
        ),
        "accuracy_by_field": {
            field: field_hits[field] / total
            for field in FIELDS
        },
        "raw_json_validity": (
            mean(r["raw_json_valid"] for r in results)
        ),
        "json_validity": (
            mean(r["json_valid"] for r in results)
        ),
        "schema_validity": (
            mean(r["schema_valid"] for r in results)
        ),
        "missing_field_accuracy": (
            correct_missing_fields / max(missing_fields, 1)
        ),
        "missing_field_hallucinations": hallucinated_fields,
        "mean_latency": (
            round(mean(r["latency"] for r in results), 4)
        ),
        "total_tokens": sum(
            r["usage"].get("total_tokens", 0)
            for r in results
        ),
    }

    report = {
        "metrics": metrics,
        "results": results,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)

    print(json.dumps(
        metrics,
        ensure_ascii=False,
        indent=2,
    ))

    print(f"\nReport saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()