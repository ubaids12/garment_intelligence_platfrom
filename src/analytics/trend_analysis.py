import pandas as pd

from src.analytics.sentiment_analytics import SENTIMENTS


DATE_COLUMNS = ("date", "review_date", "created_at", "timestamp", "datetime")


def _find_date_column(columns):
    normalized_columns = {column.casefold(): column for column in columns}
    return next(
        (normalized_columns[name] for name in DATE_COLUMNS if name in normalized_columns),
        None,
    )


def build_trend_analysis(feedback_df, date_column=None):
    if date_column is None:
        date_column = _find_date_column(feedback_df.columns)
    if date_column is None or date_column not in feedback_df.columns:
        return {
            "available": False,
            "date_column": None,
            "valid_dates": 0,
            "invalid_dates": 0,
            "chart_data": [],
        }
    if "review_sentiment" not in feedback_df.columns:
        raise ValueError("Missing required sentiment column 'review_sentiment'")

    parsed_dates = pd.to_datetime(feedback_df[date_column], errors="coerce", utc=True)
    valid = parsed_dates.notna()
    dated_feedback = feedback_df.loc[valid, ["review_sentiment"]].copy()
    dated_feedback["date"] = parsed_dates.loc[valid].dt.strftime("%Y-%m-%d")

    chart_data = []
    for date, rows in dated_feedback.groupby("date", sort=True):
        counts = {
            sentiment: int((rows["review_sentiment"] == sentiment).sum())
            for sentiment in SENTIMENTS
        }
        total_reviews = len(rows)
        percentages = {
            sentiment: round(count / total_reviews * 100, 2)
            for sentiment, count in counts.items()
        }
        chart_data.append({
            "date": date,
            "total_reviews": total_reviews,
            "counts": counts,
            "percentages": percentages,
            "positive_percentage": percentages["positive"],
        })

    valid_dates = int(valid.sum())
    return {
        "available": valid_dates > 0,
        "date_column": date_column,
        "valid_dates": valid_dates,
        "invalid_dates": int((~valid).sum()),
        "chart_data": chart_data,
    }
