import pandas as pd

from src.analytics.report_generator import generate_analytics_report
from src.data.preprocess import preprocess_dataset
from src.nlp.aspect_sentiment import analyze_aspects
from src.nlp.attribute_extractor import extract_attributes
from src.nlp.embedding_generator import generate_embeddings
from src.nlp.feedback_clustering import cluster_feedback
from src.nlp.semantic_matcher import match_attributes
from src.nlp.sentiment_analyzer import analyze_sentiment
from src.quality.quality_scorer import score_feedback


def analyze_feedback_dataset(dataframe):
    cleaned_df = preprocess_dataset(dataframe)
    cleaned_df["extracted_attributes"] = (
        cleaned_df["cleaned_feedback"].apply(extract_attributes)
    )

    feedback_texts = cleaned_df["cleaned_feedback"].tolist()
    embeddings = generate_embeddings(feedback_texts)
    cleaned_df["semantic_attributes"] = match_attributes(
        feedback_texts, embeddings
    )
    cleaned_df["semantic_cluster"] = cluster_feedback(
        feedback_texts, embeddings
    )
    cleaned_df["aspect_sentiment"] = (
        cleaned_df["cleaned_feedback"].apply(analyze_aspects)
    )
    cleaned_df["review_sentiment"] = cleaned_df["cleaned_feedback"].apply(
        lambda text: analyze_sentiment(text)["sentiment"]
    )
    cleaned_df["feedback_quality"] = (
        cleaned_df["feedback"].apply(score_feedback)
    )

    analytics = generate_analytics_report(cleaned_df)
    return cleaned_df, analytics
