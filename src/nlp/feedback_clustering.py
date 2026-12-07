import math

import numpy as np
from sklearn.cluster import KMeans

from src.nlp.embedding_generator import generate_embeddings


def cluster_feedback(texts, embeddings=None, n_clusters=None):
    if len(texts) < 3:
        return [None] * len(texts)

    if embeddings is None:
        embeddings = generate_embeddings(texts)

    sample_count = len(texts)
    if n_clusters is None:
        n_clusters = min(
            max(2, round(math.sqrt(sample_count / 2))),
            sample_count - 1,
        )
    if not 1 <= n_clusters < sample_count:
        raise ValueError("n_clusters must be between 1 and the number of reviews - 1")

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(np.asarray(embeddings, dtype=float))
    return [int(label) for label in labels]
