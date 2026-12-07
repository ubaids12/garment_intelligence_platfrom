from src.analytics.sentiment_analytics import SENTIMENTS
from src.nlp.attribute_extractor import ATTRIBUTE_KEYWORDS


def build_attribute_analytics(feedback_df, aspect_column="aspect_sentiment"):
    if aspect_column not in feedback_df.columns:
        raise ValueError(f"Missing required aspect column '{aspect_column}'")

    counts = {
        attribute: {sentiment: 0 for sentiment in SENTIMENTS}
        for attribute in ATTRIBUTE_KEYWORDS
    }

    for aspects in feedback_df[aspect_column]:
        if not isinstance(aspects, dict):
            continue
        for attribute, result in aspects.items():
            if attribute not in counts or not isinstance(result, dict):
                continue
            sentiment = result.get("sentiment")
            if sentiment in counts[attribute]:
                counts[attribute][sentiment] += 1

    chart_data = []
    for attribute, sentiment_counts in counts.items():
        total_mentions = sum(sentiment_counts.values())
        percentages = {
            sentiment: (
                round(count / total_mentions * 100, 2)
                if total_mentions else 0.0
            )
            for sentiment, count in sentiment_counts.items()
        }
        chart_data.append({
            "attribute": attribute,
            "total_mentions": total_mentions,
            "counts": sentiment_counts,
            "percentages": percentages,
        })

    return {"chart_data": chart_data}
