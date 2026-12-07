from src.matching.reviewer_profiles import ReviewerProfile, history_mentions


WEIGHTS = {
    "fit": 0.35,
    "category": 0.25,
    "preference": 0.20,
    "experience": 0.20,
}
EXPERIENCE_REFERENCE_COUNT = 5


def _compatibility_score(required_value, preferences):
    required = required_value.strip().casefold()
    return any(
        preference.strip().casefold() == required
        for preference in preferences
    )


def score_reviewer(profile: ReviewerProfile, requirements):
    fit_match = _compatibility_score(
        requirements["required_fit"],
        profile.fit_preferences,
    )
    category_match = _compatibility_score(
        requirements["garment_category"],
        profile.preferred_categories,
    )
    fabric_match = _compatibility_score(
        requirements["fabric"],
        profile.fabric_preferences,
    )

    requirement_terms = (
        requirements["garment_category"],
        requirements["required_fit"],
        requirements["fabric"],
    )
    history_matches = sum(
        history_mentions(profile.previous_feedback_history, term)
        for term in requirement_terms
    )
    history_score = 100 * history_matches / len(requirement_terms)
    session_score = min(
        profile.relevant_testing_experience / EXPERIENCE_REFERENCE_COUNT,
        1.0,
    ) * 100
    experience_score = round(0.7 * session_score + 0.3 * history_score, 2)

    dimension_scores = {
        "fit": 100 if fit_match else 0,
        "category": 100 if category_match else 0,
        "preference": 100 if fabric_match else 0,
        "experience": experience_score,
    }
    session_label = (
        "session"
        if profile.relevant_testing_experience == 1
        else "sessions"
    )
    match_score = round(
        sum(dimension_scores[name] * weight for name, weight in WEIGHTS.items()),
        2,
    )

    return {
        "reviewer_id": profile.reviewer_id,
        "match_score": match_score,
        "components": {
            "fit": {
                "score": dimension_scores["fit"],
                "explanation": (
                    "Preferred fit matches the requested fit."
                    if fit_match else
                    "Preferred fit does not match the requested fit."
                ),
            },
            "category": {
                "score": dimension_scores["category"],
                "explanation": (
                    "Preferred categories include the requested garment."
                    if category_match else
                    "Preferred categories do not include the requested garment."
                ),
            },
            "preference": {
                "score": dimension_scores["preference"],
                "explanation": (
                    "Fabric preference matches the requested fabric."
                    if fabric_match else
                    "Fabric preference does not match the requested fabric."
                ),
            },
            "experience": {
                "score": experience_score,
                "explanation": (
                    f"{profile.relevant_testing_experience} relevant testing "
                    f"{session_label}; {history_matches} of "
                    f"{len(requirement_terms)} "
                    "requirement terms appear in feedback history."
                ),
            },
        },
    }
