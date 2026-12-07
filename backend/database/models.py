from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.connection import Base


def _new_id():
    return uuid4().hex


def _utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    display_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )


class Dataset(Base):
    __tablename__ = "datasets"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    user_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )
    original_record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    processed_record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    analytics_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    reviews: Mapped[list["Review"]] = relationship(
        back_populates="dataset",
        cascade="all, delete-orphan",
    )


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        Index("ix_reviews_dataset_id_id", "dataset_id", "id"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    dataset_id: Mapped[str] = mapped_column(
        ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reviewer_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_feedback: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str | None] = mapped_column(String(150), nullable=True)
    review_date: Mapped[str | None] = mapped_column(String(100), nullable=True)
    rating: Mapped[object | None] = mapped_column(JSON, nullable=True)
    review_sentiment: Mapped[str] = mapped_column(String(20), nullable=False)
    semantic_cluster: Mapped[int | None] = mapped_column(Integer, nullable=True)
    semantic_attributes: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    source_data: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    dataset: Mapped[Dataset] = relationship(back_populates="reviews")
    attributes: Mapped[list["Attribute"]] = relationship(
        back_populates="review",
        cascade="all, delete-orphan",
    )
    sentiment_results: Mapped[list["SentimentResult"]] = relationship(
        back_populates="review",
        cascade="all, delete-orphan",
    )
    quality_score: Mapped["QualityScore | None"] = relationship(
        back_populates="review",
        cascade="all, delete-orphan",
        uselist=False,
    )


class Attribute(Base):
    __tablename__ = "attributes"
    __table_args__ = (
        UniqueConstraint("review_id", "name", "source", name="uq_review_attribute_source"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    review_id: Mapped[str] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False)
    matched_keywords: Mapped[list | None] = mapped_column(JSON, nullable=True)
    similarity: Mapped[float | None] = mapped_column(Float, nullable=True)

    review: Mapped[Review] = relationship(back_populates="attributes")


class SentimentResult(Base):
    __tablename__ = "sentiment_results"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    review_id: Mapped[str] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attribute_name: Mapped[str] = mapped_column(String(80), nullable=False)
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    evidence: Mapped[str] = mapped_column(Text, nullable=False, default="")

    review: Mapped[Review] = relationship(back_populates="sentiment_results")


class QualityScore(Base):
    __tablename__ = "quality_scores"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    review_id: Mapped[str] = mapped_column(
        ForeignKey("reviews.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    overall_score: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    dimensions: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    review: Mapped[Review] = relationship(back_populates="quality_score")


class Reviewer(Base):
    __tablename__ = "reviewers"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    preferred_categories: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    fit_preferences: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    fabric_preferences: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    previous_feedback_history: Mapped[str] = mapped_column(Text, nullable=False, default="")
    relevant_testing_experience: Mapped[int] = mapped_column(Integer, nullable=False)


class MatchingResult(Base):
    __tablename__ = "matching_results"
    __table_args__ = (
        Index("ix_matching_results_run_rank", "match_run_id", "rank"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_new_id)
    match_run_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    reviewer_id: Mapped[str] = mapped_column(
        ForeignKey("reviewers.id"), nullable=False, index=True
    )
    requirements: Mapped[dict] = mapped_column(JSON, nullable=False)
    match_score: Mapped[float] = mapped_column(Float, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    components: Mapped[dict] = mapped_column(JSON, nullable=False)
