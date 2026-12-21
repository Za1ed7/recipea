import numpy as np
import pytest

from recipea.data import Recipe
from recipea.search import RecipeSearch


class FakeModel:
    def encode(self, texts, **kwargs):
        vectors = []
        for text in texts:
            value = text.lower()
            if "вишн" in value or "cherry" in value:
                vectors.append([1.0, 0.0, 0.0])
            elif "картоф" in value or "potato" in value:
                vectors.append([0.0, 1.0, 0.0])
            else:
                vectors.append([0.0, 0.0, 1.0])
        return np.asarray(vectors, dtype=np.float32)


def make_search():
    recipes = [
        Recipe("Пирог с вишней", ("вишня", "мука"), "Выпекать"),
        Recipe("Творожный пирог", ("творог", "вишня"), "Смешать"),
        Recipe("Картофельная запеканка", ("картофель", "сыр"), "Запекать"),
    ]
    vectors = np.asarray([[1, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    return RecipeSearch(recipes, FakeModel(), vectors)


def test_empty_query_returns_no_results():
    assert make_search().find_recipes("   ") == []


def test_semantic_similarity_ranks_related_recipes_first():
    results = make_search().find_recipes("вишневый десерт", top_n=2)
    assert [item.recipe.name for item in results] == ["Пирог с вишней", "Творожный пирог"]


def test_keyword_prefilter_does_not_remove_fallback_results():
    results = make_search().find_recipes("что-нибудь вкусное", top_n=3)
    assert len(results) == 3


def test_top_n_must_be_positive():
    with pytest.raises(ValueError):
        make_search().find_recipes("пирог", top_n=0)
