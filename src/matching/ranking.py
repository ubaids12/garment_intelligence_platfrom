from src.matching.matching_engine import score_reviewer


def rank_reviewers(profiles, requirements):
    matches = [
        score_reviewer(profile, requirements)
        for profile in profiles
    ]
    matches.sort(key=lambda result: (-result["match_score"], result["reviewer_id"]))

    for rank, match in enumerate(matches, start=1):
        match["rank"] = rank
    return matches
