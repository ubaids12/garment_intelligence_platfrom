from src.nlp.aspect_sentiment import analyze_aspects
from src.nlp.sentiment_analyzer import analyze_sentiment


def test_fabric_positive_and_fit_negative_in_same_review():
    result = analyze_aspects(
        "The fabric is excellent, but the fitting is uncomfortable."
    )

    assert result["fabric"]["sentiment"] == "positive"
    assert result["fabric"]["score"] == 1
    assert "fabric is excellent" in result["fabric"]["evidence"]
    assert result["fit"]["sentiment"] == "negative"
    assert result["fit"]["score"] == -1
    assert "fitting is uncomfortable" in result["fit"]["evidence"]


def test_negation_reverses_positive_sentiment():
    result = analyze_sentiment("The fabric is not soft")

    assert result["sentiment"] == "negative"
    assert result["score"] == -1


def test_neutral_text_has_zero_score():
    result = analyze_sentiment("The shirt arrived")

    assert result["sentiment"] == "neutral"
    assert result["score"] == 0


def test_multiple_opinions_aggregate_for_one_attribute():
    result = analyze_aspects(
        "The sleeves are tight, but the cotton feels soft."
    )

    assert result["fabric"]["sentiment"] == "positive"
    assert result["fit"]["sentiment"] == "negative"
