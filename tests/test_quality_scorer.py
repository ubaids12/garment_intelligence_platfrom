from src.quality.quality_scorer import score_feedback


def test_detailed_actionable_feedback_scores_higher_than_vague_feedback():
    vague = score_feedback("Good product.")
    detailed = score_feedback(
        "The cotton fabric is breathable, but the sleeves become "
        "uncomfortable after wearing it for a few hours."
    )

    assert detailed["overall_score"] > vague["overall_score"]
    assert detailed["category"] == "High"
    assert vague["category"] == "Low"


def test_quality_result_has_weighted_dimensions_and_explanations():
    result = score_feedback(
        "The cotton fabric is soft, but the sleeves are too tight."
    )

    assert 0 <= result["overall_score"] <= 100
    assert result["category"] in {"Low", "Medium", "High"}
    assert set(result["dimensions"]) == {
        "relevance",
        "specificity",
        "detail",
        "clarity",
        "actionability",
    }
    assert all(
        0 <= dimension["score"] <= 100 and dimension["explanation"]
        for dimension in result["dimensions"].values()
    )


def test_non_garment_feedback_gets_low_relevance_and_specificity():
    result = score_feedback("Good product.")

    assert result["dimensions"]["relevance"]["score"] < 60
    assert result["dimensions"]["specificity"]["score"] == 10


def test_empty_feedback_returns_valid_low_quality_result():
    result = score_feedback("")

    assert result["overall_score"] == 13
    assert result["category"] == "Low"
    assert result["dimensions"]["clarity"]["score"] == 0
