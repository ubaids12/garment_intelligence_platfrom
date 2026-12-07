import re


POSITIVE_WORDS = {
    "excellent", "soft", "comfortable", "beautiful", "attractive",
    "lightweight", "breathable", "smooth", "cozy", "good", "great",
    "lovely", "perfect", "nice", "easy", "wearable", "fashionable",
}

NEGATIVE_WORDS = {
    "uncomfortable", "rough", "itchy", "scratchy", "tight", "loose",
    "baggy", "poor", "bad", "terrible", "heavy", "irritating",
    "unwearable", "disappointing",
}

NEGATION_WORDS = {
    "not", "no", "never", "hardly", "barely", "without",
    "isn't", "wasn't", "weren't", "don't", "doesn't", "didn't",
}


def analyze_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        return {"sentiment": "neutral", "score": 0}

    words = re.findall(r"[a-z]+(?:n't)?", text.lower())
    score = 0

    for index, word in enumerate(words):
        prior_words = words[max(0, index - 3):index]
        negated = any(negation in prior_words for negation in NEGATION_WORDS)

        if word in POSITIVE_WORDS:
            score += -1 if negated else 1
        elif word in NEGATIVE_WORDS:
            score += 1 if negated else -1

    if score > 0:
        return {"sentiment": "positive", "score": score}
    if score < 0:
        return {"sentiment": "negative", "score": score}
    return {"sentiment": "neutral", "score": 0}
