from datetime import date, datetime
import math
import uuid

import numpy as np
import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database.models import (
    Attribute,
    Dataset,
    QualityScore,
    Review,
    SentimentResult,
)


def _json_safe(value):
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return value.isoformat()
    if isinstance(value, np.generic):
        value = value.item()
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if pd.isna(value):
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _source_value(row, source_columns, names):
    matches = {column.casefold(): column for column in source_columns}
    for name in names:
        column = matches.get(name.casefold())
        if column is not None:
            return _json_safe(row[column])
    return None


def create_dataset(
    session: Session,
    filename: str,
    original_record_count: int,
    source_columns: list[str],
    analyzed_df: pd.DataFrame,
    analytics: dict,
):
    dataset = Dataset(
        id=uuid.uuid4().hex,
        filename=filename,
        original_record_count=original_record_count,
        processed_record_count=len(analyzed_df),
        analytics_json=_json_safe(analytics),
    )
    session.add(dataset)

    reviews = []
    child_rows = []
    for _, row in analyzed_df.iterrows():
        source_data = {
            column: _json_safe(row[column])
            for column in source_columns
        }
        semantic_cluster = _json_safe(row["semantic_cluster"])
        review = Review(
            id=uuid.uuid4().hex,
            dataset_id=dataset.id,
            reviewer_id=_source_value(
                row, source_columns, ("participant_id", "reviewer_id")
            ),
            feedback=str(row["feedback"]),
            cleaned_feedback=str(row["cleaned_feedback"]),
            category=_source_value(row, source_columns, ("category",)),
            review_date=_source_value(
                row,
                source_columns,
                ("date", "review_date", "created_at", "timestamp", "datetime"),
            ),
            rating=_source_value(row, source_columns, ("rating",)),
            review_sentiment=str(row["review_sentiment"]),
            semantic_cluster=(
                int(semantic_cluster) if semantic_cluster is not None else None
            ),
            semantic_attributes=_json_safe(row["semantic_attributes"]),
            source_data=source_data,
        )
        reviews.append(review)
        session.add(review)

        for attribute_name, keywords in row["extracted_attributes"].items():
            child_rows.append(Attribute(
                review_id=review.id,
                name=attribute_name,
                source="keyword",
                matched_keywords=_json_safe(keywords),
            ))
        for attribute_name, similarity in row["semantic_attributes"].items():
            child_rows.append(Attribute(
                review_id=review.id,
                name=attribute_name,
                source="semantic",
                similarity=float(similarity),
            ))
        for attribute_name, result in row["aspect_sentiment"].items():
            child_rows.append(SentimentResult(
                review_id=review.id,
                attribute_name=attribute_name,
                sentiment=result["sentiment"],
                score=int(result["score"]),
                evidence=result["evidence"],
            ))

        quality = row["feedback_quality"]
        child_rows.append(QualityScore(
            review_id=review.id,
            overall_score=int(quality["overall_score"]),
            category=quality["category"],
            dimensions=_json_safe(quality["dimensions"]),
        ))

    session.add_all(child_rows)
    return dataset, reviews


def list_datasets(session: Session, limit: int, offset: int):
    statement = (
        select(Dataset)
        .order_by(Dataset.uploaded_at.desc(), Dataset.id)
        .limit(limit)
        .offset(offset)
    )
    return list(session.scalars(statement))


def get_dataset(session: Session, dataset_id: str):
    return session.get(Dataset, dataset_id)


def get_review(session: Session, review_id: str):
    return session.get(Review, review_id)


def list_dataset_reviews(session: Session, dataset_id: str, limit: int, offset: int):
    total = session.scalar(
        select(func.count(Review.id)).where(Review.dataset_id == dataset_id)
    )
    reviews = session.scalars(
        select(Review)
        .where(Review.dataset_id == dataset_id)
        .order_by(Review.id)
        .limit(limit)
        .offset(offset)
    )
    return int(total or 0), list(reviews)
