import re

from src.analytics.attribute_analytics import build_attribute_analytics
from src.analytics.category_analysis import build_category_analysis
from src.analytics.sentiment_analytics import build_sentiment_analytics
from src.analytics.trend_analysis import build_trend_analysis


def build_common_complaints(feedback_df, aspect_column="aspect_sentiment"):
    if aspect_column not in feedback_df.columns:
        raise ValueError(f"Missing required aspect column '{aspect_column}'")

    complaint_counts = {}
    for aspects in feedback_df[aspect_column]:
        if not isinstance(aspects, dict):
            continue
        review_complaints = {}
        for attribute, result in aspects.items():
            if not isinstance(result, dict) or result.get("sentiment") != "negative":
                continue
            for evidence in result.get("evidence", "").split("|"):
                normalized = re.sub(r"[^a-z0-9\s]", " ", evidence.casefold())
                normalized = re.sub(r"\s+", " ", normalized).strip()
                if normalized:
                    review_complaints.setdefault(normalized, set()).add(attribute)

        for complaint, attributes in review_complaints.items():
            entry = complaint_counts.setdefault(
                complaint,
                {"count": 0, "attributes": set()},
            )
            entry["count"] += 1
            entry["attributes"].update(attributes)

    total_complaints = sum(
        complaint["count"] for complaint in complaint_counts.values()
    )
    ranked_complaints = sorted(
        complaint_counts.items(),
        key=lambda item: (-item[1]["count"], item[0]),
    )
    chart_data = [
        {
            "complaint": complaint,
            "attributes": sorted(details["attributes"]),
            "count": details["count"],
            "percentage": round(details["count"] / total_complaints * 100, 2),
        }
        for complaint, details in ranked_complaints[:10]
    ]
    return {
        "total_complaints": total_complaints,
        "chart_data": chart_data,
    }


def build_quality_analytics(feedback_df, quality_column="feedback_quality"):
    category_counts = {"Low": 0, "Medium": 0, "High": 0}
    score_total = 0.0
    score_count = 0
    dimension_totals = {}
    dimension_counts = {}

    if quality_column not in feedback_df.columns:
        return {
            "available": False,
            "total_scored_reviews": 0,
            "average_score": None,
            "category_counts": category_counts,
            "dimension_averages": {},
        }

    for quality in feedback_df[quality_column]:
        if not isinstance(quality, dict):
            continue

        score = quality.get("overall_score")
        if isinstance(score, (int, float)) and not isinstance(score, bool):
            score_total += score
            score_count += 1

        category = quality.get("category")
        if category in category_counts:
            category_counts[category] += 1

        dimensions = quality.get("dimensions")
        if not isinstance(dimensions, dict):
            continue
        for name, result in dimensions.items():
            if not isinstance(result, dict):
                continue
            dimension_score = result.get("score")
            if (
                isinstance(dimension_score, (int, float))
                and not isinstance(dimension_score, bool)
            ):
                dimension_totals[name] = (
                    dimension_totals.get(name, 0.0) + dimension_score
                )
                dimension_counts[name] = dimension_counts.get(name, 0) + 1

    return {
        "available": score_count > 0,
        "total_scored_reviews": score_count,
        "average_score": (
            round(score_total / score_count, 2) if score_count else None
        ),
        "category_counts": category_counts,
        "dimension_averages": {
            name: round(dimension_totals[name] / dimension_counts[name], 2)
            for name in dimension_totals
        },
    }


def generate_analytics_report(feedback_df):
    return {
        "sentiment": build_sentiment_analytics(feedback_df),
        "attribute_sentiment": build_attribute_analytics(feedback_df),
        "quality": build_quality_analytics(feedback_df),
        "categories": build_category_analysis(feedback_df),
        "common_complaints": build_common_complaints(feedback_df),
        "trends": build_trend_analysis(feedback_df),
    }
