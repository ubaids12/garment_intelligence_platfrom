import os
from functools import lru_cache
from pathlib import Path

import numpy as np


MODEL_NAME = os.getenv(
    "GARMENT_SENTENCE_TRANSFORMER_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)
MODEL_CACHE = Path(__file__).resolve().parents[2] / "models"


class EmbeddingModelError(RuntimeError):
    """Raised when the local sentence embedding model cannot be loaded."""


@lru_cache(maxsize=1)
def get_embedding_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise EmbeddingModelError(
            "Sentence-Transformers is not installed. Install requirements.txt."
        ) from exc

    try:
        return SentenceTransformer(
            MODEL_NAME,
            cache_folder=str(MODEL_CACHE),
            device="cpu",
        )
    except Exception as exc:
        raise EmbeddingModelError(
            f"Unable to load embedding model '{MODEL_NAME}': {exc}"
        ) from exc


def generate_embeddings(texts):
    if not texts:
        return np.empty((0, 0), dtype=np.float32)

    model = get_embedding_model()
    try:
        embeddings = model.encode(
            texts,
            batch_size=64,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
    except Exception as exc:
        raise EmbeddingModelError(f"Unable to generate text embeddings: {exc}") from exc
    return np.asarray(embeddings, dtype=np.float32)
