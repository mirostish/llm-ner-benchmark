import pytest

from scripts.evaluate_legal import (
    normalize_field,
    semantic_match,
    evaluate_results,
)


@pytest.mark.parametrize(
    "field",
    ["amounts", "deadlines"],
)
def test_empty_collection_equivalence(field):
    assert semantic_match(field, None, [])
    assert semantic_match(field, [], None)


def test_non_empty_amount_is_not_missing():
    amount = [
        {
            "value": 1000,
            "currency": "RUB",
        }
    ]

    assert not semantic_match(
        "amounts",
        None,
        amount,
    )


def test_non_empty_deadline_is_not_missing():
    assert not semantic_match(
        "deadlines",
        None,
        ["30 дней"],
    )


def test_scalar_field_not_normalized():
    assert normalize_field(
        "signing_date",
        [],
    ) == []

    assert not semantic_match(
        "signing_date",
        None,
        [],
    )


@pytest.mark.parametrize(
    "amounts,semantic_accuracy,hallucinations,format_errors",
    [
        (None, 1.0, 0, 0),
        ([], 1.0, 0, 1),
        (
            [{"value": 1000, "currency": "RUB"}],
            0.0,
            1,
            0,
        ),
    ],
)
def test_missing_field_metrics(
    amounts,
    semantic_accuracy,
    hallucinations,
    format_errors,
):
    ground_truth = {
        "parties": [],
        "signing_date": "2026-12-18",
        "valid_until": "2027-12-18",
        "amounts": None,
        "deadlines": ["30 дней"],
    }

    documents = [
        {
            "id": "test_001",
            "type": "test",
            "ground_truth": ground_truth,
        }
    ]

    predictions = [
        {
            "id": "test_001",
            "prediction": {
                **ground_truth,
                "amounts": amounts,
            },
            "raw_json_valid": True,
            "json_valid": True,
            "schema_valid": True,
            "latency": 0.1,
            "usage": {"total_tokens": 100},
        }
    ]

    report = evaluate_results(
        documents,
        predictions,
    )

    metrics = report["metrics"]

    assert (
        metrics["semantic_missing_field_accuracy"]
        == semantic_accuracy
    )

    assert (
        metrics["missing_field_hallucinations"]
        == hallucinations
    )

    assert (
        metrics["missing_value_format_mismatches"]
        == format_errors
    )