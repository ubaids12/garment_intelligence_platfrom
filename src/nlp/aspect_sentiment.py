import re

from src.nlp.attribute_extractor import extract_attributes
from src.nlp.sentiment_analyzer import analyze_sentiment


SEGMENT_PATTERN = re.compile(
    r"(?<=[.!?;])\s+|,\s+|\b(?:but|however|although|yet|though|while|whereas|except)\b",
    re.IGNORECASE,
)


def _segment_text(text):
    segments = [
        segment.strip()
        for segment in SEGMENT_PATTERN.split(text)
        if segment.strip()
    ]
    return segments or [text.strip()]


def analyze_aspects(text):
    if not isinstance(text, str) or not text.strip():
        return {}

    extracted_attributes = extract_attributes(text)
    if not extracted_attributes:
        return {}

    segments = _segment_text(text)
    results = {}

    for attribute, matched_keywords in extracted_attributes.items():
        matching_segments = []

        for segment in segments:
            if any(
                re.search(r"\b" + re.escape(keyword) + r"\b", segment.lower())
                for keyword in matched_keywords
            ):
                matching_segments.append(segment)

        if not matching_segments:
            matching_segments = segments

        total_score = 0
        evidence_segments = []
        for segment in matching_segments:
            analysis = analyze_sentiment(segment)
            total_score += analysis["score"]
            if analysis["score"] != 0:
                evidence_segments.append(segment)

        if total_score > 0:
            sentiment = "positive"
        elif total_score < 0:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        results[attribute] = {
            "sentiment": sentiment,
            "score": total_score,
            "evidence": " | ".join(evidence_segments),
        }

    return results
