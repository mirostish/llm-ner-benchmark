import json
from pathlib import Path

from src.schemas import LegalResponse


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "legal" / "documents.json"


def main():
    with DATA_PATH.open(encoding="utf-8") as file:
        documents = json.load(file)

    for document in documents:
        LegalResponse.model_validate(
            document["ground_truth"]
        )

        print(
            document["id"],
            document["type"],
            "OK",
        )

    print(f"\nValidated documents: {len(documents)}")


if __name__ == "__main__":
    main()