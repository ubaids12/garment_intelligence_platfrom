from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Dataset
from backend.schemas.api import AnalyticsResponse


router = APIRouter(tags=["analytics"])


@router.get("/analytics/{dataset_id}", response_model=AnalyticsResponse)
def get_dataset_analytics(
    dataset_id: str,
    session: Session = Depends(get_db),
):
    dataset = session.get(Dataset, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "dataset_id": dataset.id,
        "analytics": dataset.analytics_json,
    }
