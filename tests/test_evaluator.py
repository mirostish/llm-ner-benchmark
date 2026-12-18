from src.evaluator import NEREvaluator


def test_perfect_prediction():
    evaluator = NEREvaluator()

    entity = {
        "start": 0,
        "end": 4,
        "label": "PER",
    }

    evaluator.update([entity], [entity])

    metrics = evaluator.compute()

    assert metrics["micro"]["f1"] == 1.0


def test_wrong_label():
    evaluator = NEREvaluator()

    gold = [
        {"start": 0, "end": 4, "label": "PER"}
    ]

    predicted = [
        {"start": 0, "end": 4, "label": "ORG"}
    ]

    evaluator.update(gold, predicted)

    metrics = evaluator.compute()["micro"]

    assert metrics["tp"] == 0
    assert metrics["fp"] == 1
    assert metrics["fn"] == 1


def test_rejected_entity_counts_as_fp():
    evaluator = NEREvaluator()

    evaluator.update(
        gold=[],
        predicted=[],
        rejected=[
            {"text": "Москва", "label": "LOC"}
        ],
    )

    metrics = evaluator.compute()["micro"]

    assert metrics["fp"] == 1
    assert metrics["tp"] == 0


def test_missing_prediction():
    evaluator = NEREvaluator()

    gold = [
        {"start": 0, "end": 4, "label": "PER"}
    ]

    evaluator.update(gold, [])

    metrics = evaluator.compute()["micro"]

    assert metrics["fn"] == 1
    assert metrics["recall"] == 0.0