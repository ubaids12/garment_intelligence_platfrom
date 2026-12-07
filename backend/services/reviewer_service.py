from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import Reviewer
from src.matching.reviewer_profiles import load_reviewer_profiles


def seed_reviewer_profiles(session: Session):
    if session.scalar(select(Reviewer.id).limit(1)) is not None:
        return

    profiles = load_reviewer_profiles()
    session.add_all([
        Reviewer(
            id=profile.reviewer_id,
            preferred_categories=profile.preferred_categories,
            fit_preferences=profile.fit_preferences,
            fabric_preferences=profile.fabric_preferences,
            previous_feedback_history=profile.previous_feedback_history,
            relevant_testing_experience=profile.relevant_testing_experience,
        )
        for profile in profiles
    ])
    session.commit()
