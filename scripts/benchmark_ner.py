import argparse
import json
from pathlib import Path
from statistics import mean

from tqdm import tqdm

from src.config import Config
from src.clients.yandex_client import YandexGPTClient
from src.clients.ollama_client import OllamaClient
from src.extractor import NERExtractor
from src.evaluator import NEREvaluator


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data" / "processed"
REPORT_DIR = ROOT_DIR / "reports"


def create_client(backend):
    if backend == "yandex":
        return YandexGPTClient(), Config.YANDEX_MODEL

    if backend == "ollama":
        return OllamaClient(), Config.OLLAMA_MODEL

    raise ValueError(f"Unknown backend: {backend}")


def run_benchmark(documents, strategy, split, backend):
    client, model_name = create_client(backend)

    extractor = NERExtractor(client=client)
    evaluator = NEREvaluator()

    results = []

    for document in tqdm(
        documents,
        desc=f"{backend} {strategy}",
    ):
        result = extractor.extract(
            text=document["text"],
            few_shot=strategy in ("few-shot", "structured"),
            structured=(strategy == "structured"),
        )

        counts = evaluator.update(
            gold=document["entities"],
            predicted=result["entities"],
            rejected=result["rejected_entities"],
        )

        results.append({
            "id": document["id"],
            "gold": document["entities"],
            "counts": counts,
            **result,
        })

    metrics = evaluator.compute()

    metrics.update({
        "backend": backend,
        "model": model_name,
        "strategy": strategy,
        "split": split,
        "documents": len(results),
        "raw_json_validity": mean(
            r["raw_json_valid"] for r in results
        ),
        "json_validity": mean(
            r["json_valid"] for r in results
        ),
        "schema_validity": mean(
            r["schema_valid"] for r in results
        ),
        "document_exact_match": mean(
            r["schema_valid"]
            and r["counts"]["fp"] == 0
            and r["counts"]["fn"] == 0
            for r in results
        ),
        "rejected_entities": sum(
            len(r["rejected_entities"])
            for r in results
        ),
        "mean_latency": round(
            mean(r["latency"] for r in results), 4
        ),
        "total_tokens": sum(
            r["usage"].get("total_tokens", 0)
            for r in results
        ),
    })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    name = (
        f"{backend}_{strategy}_{split}_{len(results)}"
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


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--backend",
        choices=["yandex", "ollama"],
        default="yandex",
    )

    parser.add_argument(
        "--split",
        choices=["dev", "test"],
        default="dev",
    )

    parser.add_argument(
        "--strategy",
        choices=[
            "zero-shot",
            "few-shot",
            "structured",
            "both",
            "all",
        ],
        default="structured",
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

    if args.strategy == "both":
        strategies = ["zero-shot", "few-shot"]

    elif args.strategy == "all":
        strategies = [
            "zero-shot",
            "few-shot",
            "structured",
        ]

    else:
        strategies = [args.strategy]

    for strategy in strategies:
        run_benchmark(
            documents,
            strategy,
            args.split,
            args.backend,
        )


if __name__ == "__main__":
    main()