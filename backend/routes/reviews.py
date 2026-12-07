from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.schemas.api import ReviewDetailResponse
from backend.services.dataset_service import get_review


router = APIRouter(tags=["reviews"])


@router.get("/reviews/{review_id}", response_model=ReviewDetailResponse)
def get_review_analysis(
    review_id: str,
    session: Session = Depends(get_db),
):
    review = get_review(session, review_id)
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")

    quality = review.quality_score
    return {
        "id": review.id,
        "dataset_id": review.dataset_id,
        "reviewer_id": review.reviewer_id,
        "feedback": review.feedback,
        "cleaned_feedback": review.cleaned_feedback,
        "category": review.category,
        "review_date": review.review_date,
        "rating": review.rating,
        "review_sentiment": review.review_sentiment,
        "semantic_cluster": review.semantic_cluster,
        "semantic_attributes": review.semantic_attributes,
        "source_data": review.source_data,
        "attributes": [
            {
                "name": attribute.name,
                "source": attribute.source,
                "matched_keywords": attribute.matched_keywords,
                "similarity": attribute.similarity,
            }
            for attribute in review.attributes
        ],
        "sentiment_results": [
            {
                "attribute_name": result.attribute_name,
                "sentiment": result.sentiment,
                "score": result.score,
                "evidence": result.evidence,
            }
            for result in review.sentiment_results
        ],
        "quality_score": (
            {
                "overall_score": quality.overall_score,
                "category": quality.category,
                "dimensions": quality.dimensions,
            }
            if quality is not None else None
        ),
    }
