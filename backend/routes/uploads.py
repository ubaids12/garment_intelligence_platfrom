import io

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pandas.errors import EmptyDataError, ParserError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.schemas.api import UploadResponse
from backend.services.analysis_service import analyze_feedback_dataset
from backend.services.dataset_service import create_dataset
from src.data.validate_dataset import validate_dataframe
from src.nlp.embedding_generator import EmbeddingModelError


router = APIRouter(tags=["datasets"])


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(
    file: UploadFile = File(...),
    session: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        dataframe = pd.read_csv(io.BytesIO(content))
    except EmptyDataError as exc:
        raise HTTPException(status_code=400, detail="CSV file is empty") from exc
    except ParserError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to parse CSV: {str(exc)}",
        ) from exc

    original_record_count = len(dataframe)
    valid, validation_message, validated_df = validate_dataframe(dataframe)
    if not valid:
        raise HTTPException(status_code=400, detail=validation_message)

    source_columns = validated_df.columns.tolist()
    try:
        analyzed_df, analytics = analyze_feedback_dataset(validated_df)
        dataset, _ = create_dataset(
            session=session,
            filename=file.filename,
            original_record_count=original_record_count,
            source_columns=source_columns,
            analyzed_df=analyzed_df,
            analytics=analytics,
        )
        session.commit()
    except EmbeddingModelError as exc:
        session.rollback()
        raise HTTPException(
            status_code=503,
            detail=f"Semantic analysis is unavailable: {str(exc)}",
        ) from exc
    except SQLAlchemyError as exc:
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to persist the uploaded dataset",
        ) from exc

    return {
        "message": "File uploaded and analyzed successfully",
        "dataset_id": dataset.id,
        "filename": file.filename,
        "original_records": original_record_count,
        "processed_records": len(analyzed_df),
        "removed_records": original_record_count - len(analyzed_df),
        "columns": analyzed_df.columns.tolist(),
        "preview": analyzed_df.head(5).fillna("").to_dict(orient="records"),
        "analytics": analytics,
    }
