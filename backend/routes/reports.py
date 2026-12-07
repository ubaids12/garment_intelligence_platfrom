from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Dataset
from backend.schemas.api import ReportResponse


router = APIRouter(tags=["reports"])


@router.get("/reports/{dataset_id}", response_model=ReportResponse)
def get_dataset_report(
    dataset_id: str,
    session: Session = Depends(get_db),
):
    dataset = session.get(Dataset, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "dataset_id": dataset.id,
        "filename": dataset.filename,
        "generated_at": dataset.uploaded_at,
        "report": dataset.analytics_json,
    }
