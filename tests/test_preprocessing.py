import pandas as pd

from src.data.preprocess import clean_text, preprocess_dataset
from src.data.validate_dataset import validate_dataframe


def test_missing_feedback_is_removed():
    df = pd.DataFrame({
        "feedback": ["Valid feedback", None, "   ", "Another feedback"],
    })

    cleaned = preprocess_dataset(df)

    assert cleaned["feedback"].tolist() == ["Valid feedback", "Another feedback"]


def test_duplicate_records_are_removed():
    df = pd.DataFrame({
        "feedback": ["Comfortable shirt", "Comfortable shirt"],
        "rating": [5, 5],
    })

    cleaned = preprocess_dataset(df)

    assert len(cleaned) == 1


def test_special_characters_are_cleaned():
    assert clean_text("<b>Soft & cotton!!!</b> 123") == "soft cotton"


def test_validate_dataframe_rejects_missing_column():
    valid, message, df = validate_dataframe(pd.DataFrame({"rating": [5]}))

    assert valid is False
    assert message == "Missing required feedback column"
    assert df is None


def test_validate_dataframe_rejects_empty_file():
    valid, message, df = validate_dataframe(pd.DataFrame())

    assert valid is False
    assert message == "CSV file is empty"
    assert df is None


def test_validate_dataframe_normalizes_kaggle_clothing_review_columns():
    source = pd.DataFrame({
        "Review Text": ["Soft cotton fabric", "Great fit"],
        "Class Name": ["Dresses", "Pants"],
        "Rating": [5, 4],
    })

    valid, message, normalized = validate_dataframe(source)

    assert valid is True
    assert message == "Dataset validated successfully"
    assert normalized["feedback"].tolist() == ["Soft cotton fabric", "Great fit"]
    assert normalized["category"].tolist() == ["Dresses", "Pants"]
    assert normalized["Rating"].tolist() == [5, 4]
