import numpy as np

from recipea.data import Recipe
from recipea.embeddings import load_or_create_embeddings


class CountingModel:
    def __init__(self):
        self.calls = 0

    def encode(self, texts, **kwargs):
        self.calls += 1
        return np.asarray([[1.0, 0.0] for _ in texts], dtype=np.float32)


class FailingModel:
    def encode(self, *args, **kwargs):
        raise AssertionError("A valid cache should be reused without encoding")


def test_embeddings_cache_is_reused_when_fingerprints_match(tmp_path):
    recipes = [Recipe("Soup", ("carrot",), "Boil")]
    model = CountingModel()
    first = load_or_create_embeddings(
        recipes, model, model_name="test-model", dataset_sha256="abc", cache_dir=tmp_path
    )
    second = load_or_create_embeddings(
        recipes, FailingModel(), model_name="test-model", dataset_sha256="abc", cache_dir=tmp_path
    )
    assert model.calls == 1
    assert np.allclose(first, second)


def test_embeddings_cache_is_invalidated_when_dataset_changes(tmp_path):
    recipes = [Recipe("Soup", ("carrot",), "Boil")]
    first_model = CountingModel()
    load_or_create_embeddings(
        recipes, first_model, model_name="test-model", dataset_sha256="old", cache_dir=tmp_path
    )
    second_model = CountingModel()
    load_or_create_embeddings(
        recipes, second_model, model_name="test-model", dataset_sha256="new", cache_dir=tmp_path
    )
    assert second_model.calls == 1
