import json
from pathlib import Path

import pandas as pd

from src.nlp.attribute_extractor import extract_attributes
from src.nlp.embedding_generator import generate_embeddings
from src.nlp.semantic_matcher import match_attributes


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EXAMPLES = (
    PROJECT_ROOT / "data" / "evaluation" / "semantic_attribute_examples.csv"
)


def _micro_metrics(expected, predicted):
    true_positive = sum(len(actual & found) for actual, found in zip(expected, predicted))
    false_positive = sum(len(found - actual) for actual, found in zip(expected, predicted))
    false_negative = sum(len(actual - found) for actual, found in zip(expected, predicted))

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0.0
    )
    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0.0
    )
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def evaluate_examples(path=DEFAULT_EXAMPLES, threshold=None):
    examples = pd.read_csv(path)
    texts = examples["feedback"].astype(str).tolist()
    expected = [
        set(value.split(";"))
        for value in examples["expected_attributes"].astype(str)
    ]

    embeddings = generate_embeddings(texts)
    semantic_matches = match_attributes(
        texts,
        embeddings,
        **({"threshold": threshold} if threshold is not None else {}),
    )
    keyword_matches = [set(extract_attributes(text)) for text in texts]
    semantic_predictions = [set(result) for result in semantic_matches]

    return {
        "examples": len(texts),
        "threshold": threshold,
        "keyword_baseline": _micro_metrics(expected, keyword_matches),
        "semantic": _micro_metrics(expected, semantic_predictions),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_examples(), indent=2))
