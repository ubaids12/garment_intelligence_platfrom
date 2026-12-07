from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ReviewerMatchRequest(BaseModel):
    garment_category: str = Field(min_length=1)
    required_fit: str = Field(min_length=1)
    fabric: str = Field(min_length=1)


class MatchComponentResponse(BaseModel):
    score: float
    explanation: str


class MatchResultResponse(BaseModel):
    reviewer_id: str
    match_score: float
    rank: int
    components: dict[str, MatchComponentResponse]


class MatchingResponse(BaseModel):
    match_run_id: str
    requirements: dict[str, str]
    reviewer_count: int
    matches: list[MatchResultResponse]


class DatasetSummaryResponse(BaseModel):
    id: str
    filename: str
    uploaded_at: datetime
    original_record_count: int
    processed_record_count: int


class DatasetDetailResponse(DatasetSummaryResponse):
    analytics: dict[str, Any]


class UploadResponse(BaseModel):
    message: str
    dataset_id: str
    filename: str
    original_records: int
    processed_records: int
    removed_records: int
    columns: list[str]
    preview: list[dict[str, Any]]
    analytics: dict[str, Any]


class ReviewAttributeResponse(BaseModel):
    name: str
    source: str
    matched_keywords: list[str] | None = None
    similarity: float | None = None


class ReviewSentimentResponse(BaseModel):
    attribute_name: str
    sentiment: str
    score: int
    evidence: str


class QualityScoreResponse(BaseModel):
    overall_score: int
    category: str
    dimensions: dict[str, Any]


class ReviewDetailResponse(BaseModel):
    id: str
    dataset_id: str
    reviewer_id: str | None
    feedback: str
    cleaned_feedback: str
    category: str | None
    review_date: str | None
    rating: Any | None
    review_sentiment: str
    semantic_cluster: int | None
    semantic_attributes: dict[str, Any]
    source_data: dict[str, Any]
    attributes: list[ReviewAttributeResponse]
    sentiment_results: list[ReviewSentimentResponse]
    quality_score: QualityScoreResponse | None


class ReviewSummaryResponse(BaseModel):
    id: str
    reviewer_id: str | None
    category: str | None
    feedback: str
    review_sentiment: str


class DatasetReviewsResponse(BaseModel):
    dataset_id: str
    total_reviews: int
    limit: int
    offset: int
    reviews: list[ReviewSummaryResponse]


class AnalyticsResponse(BaseModel):
    dataset_id: str
    analytics: dict[str, Any]


class ReportResponse(BaseModel):
    dataset_id: str
    filename: str
    generated_at: datetime
    report: dict[str, Any]
