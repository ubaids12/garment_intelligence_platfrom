from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.schemas.api import MatchingResponse, ReviewerMatchRequest
from backend.services.matching_service import (
    get_matching_run,
    match_and_persist,
)


router = APIRouter(tags=["matching"])


@router.post("/match-reviewers", response_model=MatchingResponse, include_in_schema=False)
@router.post("/matching", response_model=MatchingResponse)
def match_reviewers(
    request: ReviewerMatchRequest,
    session: Session = Depends(get_db),
):
    try:
        requirements = request.model_dump()
        match_run_id, matches = match_and_persist(session, requirements)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to persist matching results",
        ) from exc

    return {
        "match_run_id": match_run_id,
        "requirements": requirements,
        "reviewer_count": len(matches),
        "matches": matches,
    }


@router.get("/matching/{match_run_id}", response_model=MatchingResponse)
def get_matching_results(
    match_run_id: str,
    session: Session = Depends(get_db),
):
    result = get_matching_run(session, match_run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Matching run not found")
    return result
