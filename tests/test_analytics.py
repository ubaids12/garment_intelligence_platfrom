import pandas as pd

from src.analytics.attribute_analytics import build_attribute_analytics
from src.analytics.category_analysis import build_category_analysis
from src.analytics.report_generator import (
    build_common_complaints,
    build_quality_analytics,
    generate_analytics_report,
)
from src.analytics.sentiment_analytics import build_sentiment_analytics
from src.analytics.trend_analysis import build_trend_analysis


def sample_feedback():
    return pd.DataFrame([
        {
            "review_sentiment": "positive",
            "aspect_sentiment": {
                "fabric": {
                    "sentiment": "positive",
                    "score": 1,
                    "evidence": "soft fabric",
                }
            },
            "category": "Jeans",
            "date": "2026-03-01",
        },
        {
            "review_sentiment": "negative",
            "aspect_sentiment": {
                "fit": {
                    "sentiment": "negative",
                    "score": -1,
                    "evidence": "The sleeves are too tight!",
                }
            },
            "category": "T-shirt",
            "date": "2026-03-01",
        },
        {
            "review_sentiment": "neutral",
            "aspect_sentiment": {
                "fit": {
                    "sentiment": "negative",
                    "score": -1,
                    "evidence": "the sleeves are too tight",
                },
                "design": {
                    "sentiment": "negative",
                    "score": -1,
                    "evidence": "the sleeves are too tight",
                },
                "fabric": {
                    "sentiment": "neutral",
                    "score": 0,
                    "evidence": "",
                },
            },
            "category": None,
            "date": "not-a-date",
        },
    ])


def test_sentiment_analytics_reports_all_classes_and_percentages():
    result = build_sentiment_analytics(sample_feedback())

    assert result["total_reviews"] == 3
    assert result["counts"] == {"positive": 1, "negative": 1, "neutral": 1}
    assert result["percentages"] == {
        "positive": 33.33,
        "negative": 33.33,
        "neutral": 33.33,
    }
    assert len(result["chart_data"]) == 3


def test_attribute_percentages_use_reviews_mentioning_each_attribute():
    result = build_attribute_analytics(sample_feedback())
    attributes = {row["attribute"]: row for row in result["chart_data"]}

    assert attributes["fabric"]["total_mentions"] == 2
    assert attributes["fabric"]["percentages"]["positive"] == 50
    assert attributes["fabric"]["percentages"]["neutral"] == 50
    assert attributes["fit"]["total_mentions"] == 2
    assert attributes["fit"]["percentages"]["negative"] == 100


def test_category_comparison_and_trends_include_valid_data_only():
    feedback = sample_feedback()
    categories = build_category_analysis(feedback)
    trends = build_trend_analysis(feedback)

    assert categories["available"] is True
    assert [row["category"] for row in categories["chart_data"]] == [
        "Jeans",
        "T-shirt",
        "Unspecified",
    ]
    assert trends["available"] is True
    assert trends["valid_dates"] == 2
    assert trends["invalid_dates"] == 1
    assert trends["chart_data"][0]["positive_percentage"] == 50


def test_common_complaints_group_normalized_negative_evidence():
    result = build_common_complaints(sample_feedback())

    assert result["total_complaints"] == 2
    assert result["chart_data"][0] == {
        "complaint": "the sleeves are too tight",
        "attributes": ["design", "fit"],
        "count": 2,
        "percentage": 100.0,
    }


def test_quality_analytics_aggregates_scores_categories_and_dimensions():
    feedback = pd.DataFrame({
        "feedback_quality": [
            {
                "overall_score": 80,
                "category": "High",
                "dimensions": {
                    "relevance": {"score": 90},
                    "specificity": {"score": 70},
                },
            },
            {
                "overall_score": 40,
                "category": "Medium",
                "dimensions": {
                    "relevance": {"score": 50},
                    "specificity": {"score": 30},
                },
            },
        ]
    })

    result = build_quality_analytics(feedback)

    assert result == {
        "available": True,
        "total_scored_reviews": 2,
        "average_score": 60,
        "category_counts": {"Low": 0, "Medium": 1, "High": 1},
        "dimension_averages": {"relevance": 70, "specificity": 50},
    }


def test_missing_category_or_date_is_reported_as_unavailable():
    feedback = sample_feedback().drop(columns=["category", "date"])

    categories = build_category_analysis(feedback)
    trends = build_trend_analysis(feedback)

    assert categories == {
        "available": False,
        "category_column": None,
        "chart_data": [],
    }
    assert trends["available"] is False
    assert trends["chart_data"] == []


def test_analytics_report_contains_chart_ready_sections():
    result = generate_analytics_report(sample_feedback())

    assert set(result) == {
        "sentiment",
        "attribute_sentiment",
        "quality",
        "categories",
        "common_complaints",
        "trends",
    }
