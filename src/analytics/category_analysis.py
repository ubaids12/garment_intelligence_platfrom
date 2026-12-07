import pandas as pd

from src.analytics.sentiment_analytics import SENTIMENTS


def _find_category_column(columns):
    return next(
        (column for column in columns if column.casefold() == "category"),
        None,
    )


def build_category_analysis(feedback_df, category_column=None):
    if category_column is None:
        category_column = _find_category_column(feedback_df.columns)
    if category_column is None or category_column not in feedback_df.columns:
        return {
            "available": False,
            "category_column": None,
            "chart_data": [],
        }
    if "review_sentiment" not in feedback_df.columns:
        raise ValueError("Missing required sentiment column 'review_sentiment'")

    grouped = {}
    for _, row in feedback_df.iterrows():
        raw_category = row[category_column]
        category = (
            str(raw_category).strip()
            if not pd.isna(raw_category)
            and str(raw_category).strip()
            else "Unspecified"
        )
        category_counts = grouped.setdefault(
            category,
            {sentiment: 0 for sentiment in SENTIMENTS},
        )
        sentiment = row["review_sentiment"]
        if sentiment in category_counts:
            category_counts[sentiment] += 1

    chart_data = []
    for category in sorted(grouped, key=str.casefold):
        counts = grouped[category]
        total_reviews = sum(counts.values())
        percentages = {
            sentiment: (
                round(count / total_reviews * 100, 2)
                if total_reviews else 0.0
            )
            for sentiment, count in counts.items()
        }
        chart_data.append({
            "category": category,
            "total_reviews": total_reviews,
            "counts": counts,
            "percentages": percentages,
        })

    return {
        "available": True,
        "category_column": category_column,
        "chart_data": chart_data,
    }
