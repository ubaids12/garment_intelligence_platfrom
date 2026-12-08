import numpy as np

from src.nlp import embedding_generator, semantic_matcher
from src.nlp.feedback_clustering import cluster_feedback


def test_embedding_generation_uses_bounded_batches_and_float32(monkeypatch):
    class FakeEmbeddingModel:
        def encode(self, texts, **kwargs):
            assert kwargs["batch_size"] == 64
            return np.ones((len(texts), 2), dtype=np.float32)

    monkeypatch.setattr(
        embedding_generator,
        "get_embedding_model",
        lambda: FakeEmbeddingModel(),
    )

    embeddings = embedding_generator.generate_embeddings(["review"] * 5000)

    assert embeddings.shape == (5000, 2)
    assert embeddings.dtype == np.float32


def test_semantic_matcher_selects_similar_attribute(monkeypatch):
    monkeypatch.setattr(
        semantic_matcher,
        "_attribute_embeddings",
        lambda: (["fit", "fabric"], np.array([[1.0, 0.0], [0.0, 1.0]])),
    )

    matches = semantic_matcher.match_attributes(
        ["I can barely move my arms"],
        embeddings=np.array([[0.99, 0.01]]),
        threshold=0.8,
    )

    assert matches[0]["fit"] > 0.99
    assert "fabric" not in matches[0]


def test_semantic_matcher_does_not_force_a_low_similarity_label(monkeypatch):
    monkeypatch.setattr(
        semantic_matcher,
        "_attribute_embeddings",
        lambda: (["fit", "fabric"], np.array([[1.0, 0.0], [0.0, 1.0]])),
    )

    matches = semantic_matcher.match_attributes(
        ["The delivery arrived yesterday"],
        embeddings=np.array([[0.7, 0.7]]),
        threshold=0.9,
    )

    assert matches == [{}]


def test_clustering_groups_similar_embeddings():
    texts = ["review 1", "review 2", "review 3", "review 4"]
    embeddings = np.array([
        [1.0, 0.0],
        [0.99, 0.01],
        [0.0, 1.0],
        [0.01, 0.99],
    ])

    labels = cluster_feedback(texts, embeddings, n_clusters=2)

    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]


def test_clustering_returns_no_cluster_for_one_review():
    assert cluster_feedback(["only one review"]) == [None]


def test_clustering_returns_no_cluster_for_two_reviews():
    assert cluster_feedback(["review 1", "review 2"]) == [None, None]


def test_automatic_clustering_can_separate_three_reviews():
    texts = ["review 1", "review 2", "review 3"]
    embeddings = np.array([
        [1.0, 0.0],
        [0.99, 0.01],
        [0.0, 1.0],
    ])

    labels = cluster_feedback(texts, embeddings)

    assert labels[0] == labels[1]
    assert labels[0] != labels[2]
