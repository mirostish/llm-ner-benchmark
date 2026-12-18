import pytest

from src.preprocessor import truncate_document


def test_short_document():
    text = "Короткий юридический документ."

    result, truncated = truncate_document(
        text,
        max_chars=100,
    )

    assert result == text
    assert truncated is False


def test_exact_limit():
    text = "Москва"

    result, truncated = truncate_document(
        text,
        max_chars=len(text),
    )

    assert result == text
    assert truncated is False


def test_empty_document():
    result, truncated = truncate_document("")

    assert result == ""
    assert truncated is False


def test_truncate_at_word_boundary():
    text = "Иван Петров работает в Москве"

    result, truncated = truncate_document(
        text,
        max_chars=16,
    )

    assert result == "Иван Петров"
    assert truncated is True
    assert len(result) <= 16


def test_preserve_complete_word():
    text = "Иван Петров работает"

    result, truncated = truncate_document(
        text,
        max_chars=11,
    )

    assert result == "Иван Петров"
    assert truncated is True


def test_newline_boundary():
    text = "Первый\nВторой\nТретий"

    result, truncated = truncate_document(
        text,
        max_chars=10,
    )

    assert result == "Первый"
    assert truncated is True


def test_tab_boundary():
    text = "Первый\tВторой"

    result, truncated = truncate_document(
        text,
        max_chars=10,
    )

    assert result == "Первый"
    assert truncated is True


def test_long_word_without_spaces():
    text = "А" * 5000

    result, truncated = truncate_document(
        text,
        max_chars=3500,
    )

    assert len(result) == 3500
    assert truncated is True


def test_long_legal_document():
    paragraph = (
        "Стороны заключили договор поставки. "
        "Оплата производится в течение 30 дней. "
    )

    text = paragraph * 100

    result, truncated = truncate_document(text)

    assert len(text) > 3500
    assert len(result) <= 3500
    assert text.startswith(result)
    assert truncated is True


@pytest.mark.parametrize("max_chars", [0, -1, -100])
def test_invalid_limit(max_chars):
    with pytest.raises(ValueError):
        truncate_document(
            "Test document",
            max_chars=max_chars,
        )