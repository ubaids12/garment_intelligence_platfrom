import re

from src.nlp.attribute_extractor import extract_attributes
from src.quality.scoring_rules import (
    ACTION_PHRASES,
    CATEGORY_THRESHOLDS,
    DETAIL_CUES,
    EXPERIENCE_TERMS,
    GARMENT_TERMS,
    GENERIC_PRODUCT_TERMS,
    ISSUE_TERMS,
    WEIGHTS,
)


TOKEN_PATTERN = re.compile(r"[a-z]+(?:[-'][a-z]+)?", re.IGNORECASE)


def _tokens(text):
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def _relevance_score(text, attributes):
    tokens = set(_tokens(text))
    if attributes:
        return 100, "Mentions garment attributes: " + ", ".join(sorted(attributes))
    if tokens & GARMENT_TERMS:
        return 85, "Names a garment or clothing item."
    if tokens & GENERIC_PRODUCT_TERMS:
        return 55, "Refers to a product, but not a specific garment."
    return 20, "Does not clearly mention a garment or garment-related feature."


def _specificity_score(attributes):
    count = len(attributes)
    if count == 0:
        return 10, "No specific garment attributes were identified."
    if count == 1:
        return 65, "Identifies 1 garment attribute."
    if count == 2:
        return 90, "Identifies 2 garment attributes."
    return 100, f"Identifies {count} garment attributes."


def _detail_score(tokens):
    word_count = len(tokens)
    if word_count <= 3:
        score = 20
        explanation = "Very short feedback provides little detail."
    elif word_count <= 6:
        score = 45
        explanation = "Short feedback provides limited detail."
    elif word_count <= 10:
        score = 70
        explanation = "Provides a moderate amount of detail."
    elif word_count <= 16:
        score = 85
        explanation = "Provides a useful level of detail."
    else:
        score = 95
        explanation = "Provides substantial detail."

    if set(tokens) & DETAIL_CUES:
        score = min(100, score + 5)
        explanation += " Includes context such as when or why the issue occurs."
    return score, explanation


def _clarity_score(text, tokens):
    if not tokens:
        return 0, "No readable words were found."
    if len(tokens) < 3:
        return 60, "The feedback is readable but too brief to communicate much context."

    score = 100
    words = [token.lower() for token in tokens]
    if len(words) > 30:
        score -= 15
    if any(len(token) > 25 for token in tokens):
        score -= 25
    if any(
        words[index] == words[index - 1] == words[index - 2]
        for index in range(2, len(words))
    ):
        score -= 20

    if score == 100:
        explanation = "Uses a readable length and contains no obvious repetition."
    else:
        explanation = "Readability is reduced by excessive length or repeated text."
    return max(0, score), explanation


def _actionability_score(text, tokens, attributes):
    token_set = set(tokens)
    lowered_text = text.lower()
    has_action_phrase = any(phrase in lowered_text for phrase in ACTION_PHRASES)
    has_issue = bool(token_set & ISSUE_TERMS)
    has_experience = bool(token_set & EXPERIENCE_TERMS)

    if has_action_phrase:
        return 100, "Includes an explicit suggestion or request for improvement."
    if attributes and has_issue and has_experience:
        return 95, "Links a garment attribute to a specific issue or wearing experience."
    if attributes and has_issue:
        return 85, "Identifies a garment attribute and a problem the brand can address."
    if attributes:
        return 70, "Identifies an attribute, but gives limited guidance for improvement."
    if has_issue:
        return 40, "Describes a problem, but does not identify the garment feature involved."
    return 10, "Offers no specific issue or actionable suggestion."


def score_feedback(text):
    """Return weighted quality score, category, and explanations by dimension."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)

    tokens = _tokens(text)
    attributes = extract_attributes(text)

    dimension_results = {}
    dimension_scores = {
        "relevance": _relevance_score(text, attributes)[0],
        "specificity": _specificity_score(attributes)[0],
        "detail": _detail_score(tokens)[0],
        "clarity": _clarity_score(text, tokens)[0],
        "actionability": _actionability_score(text, tokens, attributes)[0],
    }
    explanations = {
        "relevance": _relevance_score(text, attributes)[1],
        "specificity": _specificity_score(attributes)[1],
        "detail": _detail_score(tokens)[1],
        "clarity": _clarity_score(text, tokens)[1],
        "actionability": _actionability_score(text, tokens, attributes)[1],
    }

    for dimension, score in dimension_scores.items():
        dimension_results[dimension] = {
            "score": score,
            "explanation": explanations[dimension],
        }

    weighted_score = sum(
        dimension_scores[name] * weight for name, weight in WEIGHTS.items()
    )
    overall_score = int(weighted_score + 0.5)
    if overall_score >= CATEGORY_THRESHOLDS["high"]:
        category = "High"
    elif overall_score >= CATEGORY_THRESHOLDS["medium"]:
        category = "Medium"
    else:
        category = "Low"

    return {
        "overall_score": overall_score,
        "category": category,
        "dimensions": dimension_results,
    }
