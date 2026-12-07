from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.schemas.api import (
    DatasetDetailResponse,
    DatasetReviewsResponse,
    DatasetSummaryResponse,
)
from backend.services.dataset_service import (
    get_dataset,
    list_dataset_reviews,
    list_datasets,
)


router = APIRouter(tags=["datasets"])


def _dataset_summary(dataset):
    return {
        "id": dataset.id,
        "filename": dataset.filename,
        "uploaded_at": dataset.uploaded_at,
        "original_record_count": dataset.original_record_count,
        "processed_record_count": dataset.processed_record_count,
    }


@router.get("/datasets", response_model=list[DatasetSummaryResponse])
def get_datasets(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_db),
):
    return [
        _dataset_summary(dataset)
        for dataset in list_datasets(session, limit, offset)
    ]


@router.get("/datasets/{dataset_id}", response_model=DatasetDetailResponse)
def get_dataset_details(
    dataset_id: str,
    session: Session = Depends(get_db),
):
    dataset = get_dataset(session, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        **_dataset_summary(dataset),
        "analytics": dataset.analytics_json,
    }


@router.get(
    "/datasets/{dataset_id}/reviews",
    response_model=DatasetReviewsResponse,
)
def get_dataset_reviews(
    dataset_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_db),
):
    if get_dataset(session, dataset_id) is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    total, reviews = list_dataset_reviews(session, dataset_id, limit, offset)
    return {
        "dataset_id": dataset_id,
        "total_reviews": total,
        "limit": limit,
        "offset": offset,
        "reviews": [
            {
                "id": review.id,
                "reviewer_id": review.reviewer_id,
                "category": review.category,
                "feedback": review.feedback,
                "review_sentiment": review.review_sentiment,
            }
            for review in reviews
        ],
    }
