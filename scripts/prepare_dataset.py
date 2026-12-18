import json
import random
from collections import Counter
from itertools import islice
from pathlib import Path

from nerus import load_nerus

from src.utils.bio import bio_to_entities


ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    ROOT_DIR / "data" / "raw" / "nerus_lenta.conllu.gz"
)

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

RANDOM_STATE = 42
POOL_SIZE = 2000
DEV_SIZE = 20
TEST_SIZE = 100
MAX_CHARS = 3500


def process_document(document):
    """Convert a Nerus document to a unified JSON record."""

    sentences = []
    entities = []
    offset = 0

    for sentence in document.sents:
        text = sentence.text

        sentence_entities = bio_to_entities(
            text=text,
            tokens=sentence.tokens,
            offset=offset,
        )

        sentences.append(text)
        entities.extend(sentence_entities)

        offset += len(text) + 1

    full_text = "\n".join(sentences)

    for entity in entities:
        extracted = full_text[
            entity["start"]:entity["end"]
        ]

        if extracted != entity["text"]:
            raise ValueError("Entity span mismatch")

    return {
        "id": document.id,
        "text": full_text,
        "entities": entities,
    }


def save_dataset(records, filename):
    output_path = OUTPUT_DIR / filename

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Saved: {output_path}")


def print_statistics(records, name):
    labels = Counter(
        entity["label"]
        for record in records
        for entity in record["entities"]
    )

    print(f"\n{name} statistics")
    print(f"Documents: {len(records)}")
    print(f"Entities: {sum(labels.values())}")
    print(f"Distribution: {dict(labels)}")

    empty_documents = sum(
        not record["entities"]
        for record in records
    )

    print(f"Documents without entities: {empty_documents}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    documents = load_nerus(str(DATA_PATH))

    records = []
    errors = 0

    for document in islice(documents, POOL_SIZE):
        try:
            record = process_document(document)

            if len(record["text"]) <= MAX_CHARS:
                records.append(record)

        except ValueError:
            errors += 1

    print(f"Eligible documents: {len(records)}")
    print(f"Annotation errors: {errors}")

    sample = random.Random(RANDOM_STATE).sample(
        records,
        DEV_SIZE + TEST_SIZE,
    )

    dev_records = sample[:DEV_SIZE]
    test_records = sample[DEV_SIZE:]

    save_dataset(dev_records, "dev.json")
    save_dataset(test_records, "test.json")

    print_statistics(dev_records, "Development")
    print_statistics(test_records, "Test")


if __name__ == "__main__":
    main()