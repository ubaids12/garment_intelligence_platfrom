import pytest

from src.matching.matching_engine import score_reviewer
from src.matching.ranking import rank_reviewers
from src.matching.reviewer_profiles import ReviewerProfile, load_reviewer_profiles


REQUIREMENTS = {
    "garment_category": "Jeans",
    "required_fit": "Slim",
    "fabric": "Denim",
}


def test_synthetic_profiles_load_with_required_fields():
    profiles = load_reviewer_profiles()

    assert len(profiles) == 8
    assert profiles[0].reviewer_id == "P001"
    assert "Jeans" in profiles[0].preferred_categories
    assert profiles[0].relevant_testing_experience == 5


def test_profile_loader_rejects_fractional_testing_session_count(tmp_path):
    profile_file = tmp_path / "profiles.csv"
    profile_file.write_text(
        "reviewer_id,preferred_categories,fit_preferences,fabric_preferences,"
        "previous_feedback_history,relevant_testing_experience\n"
        'P100,Jeans,Slim,Denim,"",1.5\n',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="non-negative whole number"):
        load_reviewer_profiles(profile_file)


def test_exact_reviewer_match_scores_full_points_with_explanations():
    profile = ReviewerProfile(
        reviewer_id="P999",
        preferred_categories=["jeans"],
        fit_preferences=["SLIM"],
        fabric_preferences=["denim"],
        previous_feedback_history="Tested jeans with slim fit in denim.",
        relevant_testing_experience=5,
    )

    result = score_reviewer(profile, REQUIREMENTS)

    assert result["match_score"] == 100
    assert all(
        component["score"] == 100 and component["explanation"]
        for component in result["components"].values()
    )


def test_reviewers_are_ranked_by_weighted_score_with_stable_ties():
    profiles = load_reviewer_profiles()

    ranked = rank_reviewers(profiles, REQUIREMENTS)

    assert ranked[0]["reviewer_id"] == "P001"
    assert ranked[0]["match_score"] == 100
    assert [match["rank"] for match in ranked] == list(range(1, 9))
    assert ranked == sorted(
        ranked,
        key=lambda result: (-result["match_score"], result["reviewer_id"]),
    )
