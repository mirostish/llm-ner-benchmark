import argparse
import json
from pathlib import Path
from statistics import mean

from tqdm import tqdm

from src.clients.natasha_client import NatashaClient
from src.evaluator import NEREvaluator


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data" / "processed"
REPORT_DIR = ROOT_DIR / "reports"


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--split",
        choices=["dev", "test"],
        default="dev",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
    )

    args = parser.parse_args()

    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")

    dataset_path = DATA_DIR / f"{args.split}.json"

    with dataset_path.open(encoding="utf-8") as file:
        documents = json.load(file)

    if args.limit is not None:
        documents = documents[:args.limit]

    if not documents:
        raise ValueError("Dataset is empty")

    client = NatashaClient()
    evaluator = NEREvaluator()

    results = []

    for document in tqdm(documents, desc="Natasha NER"):
        result = client.extract(document["text"])

        counts = evaluator.update(
            gold=document["entities"],
            predicted=result["entities"],
        )

        results.append({
            "id": document["id"],
            "gold": document["entities"],
            "counts": counts,
            **result,
        })

    metrics = evaluator.compute()

    metrics.update({
        "backend": "natasha",
        "model": "natasha-news-ner",
        "strategy": "classic",
        "split": args.split,
        "documents": len(results),
        "document_exact_match": mean(
            r["counts"]["fp"] == 0
            and r["counts"]["fn"] == 0
            for r in results
        ),
        "document_coverage": 1.0,
        "raw_json_validity": None,
        "json_validity": None,
        "schema_validity": None,
        "total_tokens": None,
        "mean_latency": round(
            mean(r["latency"] for r in results), 6
        ),
    })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    name = (
        f"natasha_classic_{args.split}_{len(results)}"
    )

    metrics_path = REPORT_DIR / f"{name}_metrics.json"
    results_path = DATA_DIR / f"{name}_predictions.json"

    with metrics_path.open("w", encoding="utf-8") as file:
        json.dump(
            metrics,
            file,
            ensure_ascii=False,
            indent=2,
        )

    with results_path.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(json.dumps(
        metrics,
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()