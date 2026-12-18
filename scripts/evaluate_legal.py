import argparse
import json

from collections import Counter
from pathlib import Path
from statistics import mean


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT_DIR / "data" / "legal" / "documents.json"
)

REPORT_PATH = (
    ROOT_DIR / "reports" / "legal_results.json"
)

OUTPUT_PATH = (
    ROOT_DIR / "reports" / "legal_results_v2.json"
)

FIELDS = [
    "parties",
    "signing_date",
    "valid_until",
    "amounts",
    "deadlines",
]

NULLABLE_COLLECTIONS = {
    "amounts",
    "deadlines",
}


def normalize_field(field, value):
    """Normalize equivalent representations of missing data."""

    if field in NULLABLE_COLLECTIONS:
        if value is None or value == []:
            return None

    return value


def semantic_match(field, expected, actual):
    """Compare values after semantic normalization."""

    return (
        normalize_field(field, expected)
        == normalize_field(field, actual)
    )


def evaluate_results(documents, predictions):
    """Evaluate previously generated model responses."""

    if not documents:
        raise ValueError("Dataset is empty")

    predictions_by_id = {
        result["id"]: result
        for result in predictions
    }

    document_ids = {
        document["id"]
        for document in documents
    }

    if (
        len(predictions_by_id) != len(predictions)
        or set(predictions_by_id) != document_ids
    ):
        raise ValueError(
            "Prediction IDs do not match dataset IDs"
        )

    results = []

    strict_hits = Counter()
    semantic_hits = Counter()

    missing_fields = 0
    strict_missing_hits = 0
    semantic_missing_hits = 0

    hallucinated_fields = 0
    missing_format_mismatches = 0

    for document in documents:
        result = predictions_by_id[document["id"]]

        ground_truth = document["ground_truth"]
        prediction = result.get("prediction")

        valid_prediction = (
            isinstance(prediction, dict)
            and result.get("schema_valid", False)
        )

        strict_mismatches = []
        semantic_mismatches = []

        for field in FIELDS:
            expected = ground_truth[field]

            field_present = (
                valid_prediction
                and field in prediction
            )

            actual = (
                prediction[field]
                if field_present
                else None
            )

            strict_correct = (
                field_present
                and actual == expected
            )

            semantic_correct = (
                field_present
                and semantic_match(
                    field,
                    expected,
                    actual,
                )
            )

            strict_hits[field] += int(strict_correct)
            semantic_hits[field] += int(
                semantic_correct
            )

            mismatch = {
                "field": field,
                "expected": expected,
                "actual": actual,
            }

            if not strict_correct:
                strict_mismatches.append(mismatch)

            if not semantic_correct:
                semantic_mismatches.append(mismatch)

            # Evaluate fields absent from the source.
            if expected is None:
                missing_fields += 1

                strict_missing_hits += int(
                    strict_correct
                )

                semantic_missing_hits += int(
                    semantic_correct
                )

                if field_present:
                    normalized = normalize_field(
                        field,
                        actual,
                    )

                    if normalized is not None:
                        hallucinated_fields += 1

                    elif not strict_correct:
                        missing_format_mismatches += 1

        strict_exact_match = (
            valid_prediction
            and prediction == ground_truth
        )

        semantic_exact_match = (
            valid_prediction
            and set(prediction) == set(ground_truth)
            and not semantic_mismatches
        )

        # Preserve original response and metadata.
        results.append({
            **result,
            "id": document["id"],
            "type": document["type"],
            "exact_match": strict_exact_match,
            "semantic_exact_match": (
                semantic_exact_match
            ),
            "mismatches": strict_mismatches,
            "semantic_mismatches": (
                semantic_mismatches
            ),
        })

    total = len(results)
    total_fields = total * len(FIELDS)

    metrics = {
        "documents": total,

        "strict_document_exact_match": (
            sum(
                r["exact_match"]
                for r in results
            ) / total
        ),

        "semantic_document_exact_match": (
            sum(
                r["semantic_exact_match"]
                for r in results
            ) / total
        ),

        "strict_field_exact_match": (
            sum(strict_hits.values())
            / total_fields
        ),

        "semantic_field_exact_match": (
            sum(semantic_hits.values())
            / total_fields
        ),

        "strict_accuracy_by_field": {
            field: strict_hits[field] / total
            for field in FIELDS
        },

        "semantic_accuracy_by_field": {
            field: semantic_hits[field] / total
            for field in FIELDS
        },

        "raw_json_validity": mean(
            r["raw_json_valid"] for r in results
        ),

        "json_validity": mean(
            r["json_valid"] for r in results
        ),

        "schema_validity": mean(
            r["schema_valid"] for r in results
        ),

        "missing_fields": missing_fields,

        "strict_missing_field_accuracy": (
            strict_missing_hits / missing_fields
            if missing_fields
            else None
        ),

        "semantic_missing_field_accuracy": (
            semantic_missing_hits / missing_fields
            if missing_fields
            else None
        ),

        "missing_field_hallucinations": (
            hallucinated_fields
        ),

        "missing_value_format_mismatches": (
            missing_format_mismatches
        ),

        "mean_latency": round(
            mean(r["latency"] for r in results),
            4,
        ),

        "total_tokens": sum(
            (r.get("usage") or {}).get(
                "total_tokens", 0
            )
            for r in results
        ),
    }

    return {
        "metrics": metrics,
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate legal information extraction"
    )

    parser.add_argument(
        "--offline",
        action="store_true",
        help="Reuse previously saved model responses",
    )

    args = parser.parse_args()

    with DATA_PATH.open(encoding="utf-8") as file:
        documents = json.load(file)

    if args.offline:
        print("Offline evaluation mode")

        with REPORT_PATH.open(
            encoding="utf-8"
        ) as file:
            previous_report = json.load(file)

        predictions = previous_report["results"]

    else:
        print("Online evaluation mode")

        from src.legal_extractor import LegalExtractor

        extractor = LegalExtractor()
        predictions = []

        for document in documents:
            print(
                f"Processing {document['id']}..."
            )

            result = extractor.extract(
                document["text"],
                few_shot=True,
            )

            predictions.append({
                "id": document["id"],
                "type": document["type"],
                **result,
            })

    report = evaluate_results(
        documents,
        predictions,
    )

    report["evaluation_mode"] = (
        "offline" if args.offline else "online"
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(json.dumps(
        report["metrics"],
        ensure_ascii=False,
        indent=2,
    ))

    print(f"\nReport saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()