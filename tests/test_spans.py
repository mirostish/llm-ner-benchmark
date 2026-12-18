from src.schemas import Entity
from src.utils.spans import align_entities


def test_exact_match():
    text = "Иван живёт в Москве."

    entities = [
        Entity(text="Иван", label="PER"),
        Entity(text="Москве", label="LOC"),
    ]

    aligned, rejected = align_entities(text, entities)

    assert len(aligned) == 2
    assert len(rejected) == 0

    for entity in aligned:
        assert text[entity["start"]:entity["end"]] == entity["text"]


def test_reject_partial_match():
    text = "Иван работает в Сбере."

    entities = [
        Entity(text="Сбер", label="ORG"),
    ]

    aligned, rejected = align_entities(text, entities)

    assert len(aligned) == 0
    assert len(rejected) == 1


def test_repeated_entities():
    text = "Москва развивается. Москва растёт."

    entities = [
        Entity(text="Москва", label="LOC"),
        Entity(text="Москва", label="LOC"),
    ]

    aligned, rejected = align_entities(text, entities)

    assert len(aligned) == 2
    assert len(rejected) == 0
    assert aligned[0]["start"] != aligned[1]["start"]


def test_hallucinated_entity():
    aligned, rejected = align_entities(
        "Идёт дождь.",
        [Entity(text="Москва", label="LOC")],
    )

    assert len(aligned) == 0
    assert len(rejected) == 1


def test_empty_entities():
    aligned, rejected = align_entities("Идёт дождь.", [])

    assert aligned == []
    assert rejected == []