SENTIMENTS = ("positive", "negative", "neutral")


def build_sentiment_analytics(feedback_df, sentiment_column="review_sentiment"):
    if sentiment_column not in feedback_df.columns:
        raise ValueError(f"Missing required sentiment column '{sentiment_column}'")

    counts = {sentiment: 0 for sentiment in SENTIMENTS}
    for sentiment in feedback_df[sentiment_column]:
        if sentiment in counts:
            counts[sentiment] += 1

    total_reviews = len(feedback_df)
    percentages = {
        sentiment: round(count / total_reviews * 100, 2) if total_reviews else 0.0
        for sentiment, count in counts.items()
    }

    return {
        "total_reviews": total_reviews,
        "counts": counts,
        "percentages": percentages,
        "chart_data": [
            {
                "sentiment": sentiment,
                "count": counts[sentiment],
                "percentage": percentages[sentiment],
            }
            for sentiment in SENTIMENTS
        ],
    }
