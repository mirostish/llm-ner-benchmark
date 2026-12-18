import json
from pathlib import Path
from collections import Counter

from src.evaluator import NEREvaluator


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "processed"
REPORT_DIR = ROOT_DIR / "reports"


def analyze_predictions(records):
    full_evaluator = NEREvaluator()
    conditional_evaluator = NEREvaluator()

    finish_reasons = Counter()
    successful = 0
    filtered = 0

    for record in records:
        finish_reason = record.get("finish_reason")

        finish_reasons[str(finish_reason)] += 1

        full_evaluator.update(
            gold=record["gold"],
            predicted=record["entities"],
            rejected=record["rejected_entities"],
        )

        if finish_reason == "content_filter":
            filtered += 1

        if (
            record.get(
                "processed",
                record.get("schema_valid", False),
            )
            and finish_reason == "stop"
        ):
            successful += 1

            conditional_evaluator.update(
                gold=record["gold"],
                predicted=record["entities"],
                rejected=record["rejected_entities"],
            )

    total = len(records)

    return {
        "documents": total,
        "successful_documents": successful,
        "filtered_documents": filtered,
        "document_coverage": successful / total,
        "content_filter_rate": filtered / total,
        "finish_reasons": dict(finish_reasons),
        "end_to_end": full_evaluator.compute(),
        "conditional": (
            conditional_evaluator.compute()
            if successful
            else None
        ),
    }


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    for path in sorted(
        DATA_DIR.glob("*_predictions.json")
    ):
        with path.open(encoding="utf-8") as file:
            records = json.load(file)

        if not records:
            continue

        metrics = analyze_predictions(records)

        name = path.stem.replace(
            "_predictions",
            "_coverage",
        )

        output_path = REPORT_DIR / f"{name}.json"

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(
                metrics,
                file,
                ensure_ascii=False,
                indent=2,
            )

        conditional = metrics["conditional"]

        print(f"\n{name}")
        print(f"Coverage: {metrics['document_coverage']:.4f}")
        print(f"Filter rate: {metrics['content_filter_rate']:.4f}")
        print(
            "End-to-end F1:",
            metrics["end_to_end"]["micro"]["f1"],
        )
        print(
            "Conditional F1:",
            conditional["micro"]["f1"]
            if conditional is not None
            else "N/A",
        )


if __name__ == "__main__":
    main()