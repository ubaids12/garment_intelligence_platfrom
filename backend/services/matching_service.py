import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import MatchingResult, Reviewer
from src.matching.reviewer_profiles import ReviewerProfile
from src.matching.ranking import rank_reviewers


def match_and_persist(session: Session, requirements: dict):
    reviewers = list(session.scalars(select(Reviewer).order_by(Reviewer.id)))
    if not reviewers:
        raise RuntimeError("No reviewer profiles are available for matching")

    profiles = [
        ReviewerProfile(
            reviewer_id=reviewer.id,
            preferred_categories=reviewer.preferred_categories,
            fit_preferences=reviewer.fit_preferences,
            fabric_preferences=reviewer.fabric_preferences,
            previous_feedback_history=reviewer.previous_feedback_history,
            relevant_testing_experience=reviewer.relevant_testing_experience,
        )
        for reviewer in reviewers
    ]
    results = rank_reviewers(profiles, requirements)
    match_run_id = uuid.uuid4().hex

    session.add_all([
        MatchingResult(
            match_run_id=match_run_id,
            reviewer_id=result["reviewer_id"],
            requirements=requirements,
            match_score=result["match_score"],
            rank=result["rank"],
            components=result["components"],
        )
        for result in results
    ])
    session.commit()
    return match_run_id, results


def get_matching_run(session: Session, match_run_id: str):
    results = list(session.scalars(
        select(MatchingResult)
        .where(MatchingResult.match_run_id == match_run_id)
        .order_by(MatchingResult.rank)
    ))
    if not results:
        return None

    return {
        "match_run_id": match_run_id,
        "requirements": results[0].requirements,
        "reviewer_count": len(results),
        "matches": [
            {
                "reviewer_id": result.reviewer_id,
                "match_score": result.match_score,
                "rank": result.rank,
                "components": result.components,
            }
            for result in results
        ],
    }
