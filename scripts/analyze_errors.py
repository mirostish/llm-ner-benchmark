import json
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "processed"

STRATEGIES = [
    "zero-shot",
    "few-shot",
    "structured",
]


def main():
    for strategy in STRATEGIES:
        path = DATA_DIR / (
            f"yandex_{strategy}_dev_3_predictions.json"
        )

        with path.open(encoding="utf-8") as file:
            results = json.load(file)

        print("\n" + "=" * 60)
        print(f"Strategy: {strategy}")
        print("=" * 60)

        for result in results:
            print(f"\nDocument ID: {result['id']}")
            print("Gold entities:", len(result["gold"]))
            print("Predicted entities:", len(result["entities"]))
            print("Schema valid:", result["schema_valid"])
            print("Finish reason:", result["finish_reason"])
            print("Counts:", result["counts"])

            if result["error"]:
                print("\nError:", result["error"])
                print("Raw response:")
                print(repr(result["raw_response"]))

            if result["rejected_entities"]:
                print("\nRejected entities:")
                print(json.dumps(
                    result["rejected_entities"],
                    ensure_ascii=False,
                    indent=2,
                ))


if __name__ == "__main__":
    main()