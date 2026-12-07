from functools import lru_cache

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from src.nlp.embedding_generator import generate_embeddings


ATTRIBUTE_DESCRIPTIONS = {
    "fit": (
        "Garment fitting, sizing, tight or loose clothing, sleeves or waist "
        "that are too small, and restricted movement while wearing a shirt."
    ),
    "fabric": (
        "Fabric or material quality and texture, soft or rough cloth, "
        "breathability, weight, and irritation against the skin."
    ),
    "comfort": (
        "Comfort while wearing clothing, ease of movement, itchiness, "
        "irritation, coziness, or discomfort over time."
    ),
    "design": (
        "Garment design and visual appearance, style, color, pattern, "
        "print, neckline, and attractiveness."
    ),
}

SIMILARITY_THRESHOLD = 0.30


@lru_cache(maxsize=1)
def _attribute_embeddings():
    attributes = list(ATTRIBUTE_DESCRIPTIONS)
    descriptions = [ATTRIBUTE_DESCRIPTIONS[name] for name in attributes]
    return attributes, generate_embeddings(descriptions)


def match_attributes(texts, embeddings=None, threshold=SIMILARITY_THRESHOLD):
    if not texts:
        return []

    if embeddings is None:
        embeddings = generate_embeddings(texts)

    attributes, reference_embeddings = _attribute_embeddings()
    similarities = cosine_similarity(embeddings, reference_embeddings)
    matches = []

    for row in similarities:
        matches.append({
            attribute: round(float(score), 4)
            for attribute, score in zip(attributes, row)
            if score >= threshold
        })

    return matches


def match_attributes_for_text(text, threshold=SIMILARITY_THRESHOLD):
    if not isinstance(text, str) or not text.strip():
        return {}
    return match_attributes([text], threshold=threshold)[0]
