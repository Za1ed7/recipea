import pytest

from recipea.formatting import paginate_text


def test_paginate_respects_limit_and_reconstructs_text():
    text = ("слово " * 1000).strip()
    pages = paginate_text(text, limit=500)
    assert all(len(page) <= 500 for page in pages)
    assert " ".join(pages).replace("  ", " ") == text


def test_empty_text_returns_one_empty_page():
    assert paginate_text("") == [""]


def test_small_limit_is_rejected():
    with pytest.raises(ValueError):
        paginate_text("hello", limit=10)


def test_existing_step_numbers_are_not_duplicated():
    from recipea.formatting import _steps

    assert _steps("1. Mix flour.\n2. Add eggs.") == ["Mix flour.", "Add eggs."]
