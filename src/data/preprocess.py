
import re
import pandas as pd


def clean_text(text):
    """
    Clean individual feedback text.
    """

    if pd.isna(text):
        return ""

    if not isinstance(text, str):
        text = str(text)

    # Convert text to lowercase
    text = text.lower()

    # Remove HTML tags
    text = re.sub(r"<.*?>", "", text)

    # Remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)

    # Remove special characters and numbers
    text = re.sub(r"[^a-z\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def preprocess_dataset(df):

    # Work on a copy of the dataset
    df = df.copy()

    # Remove rows with missing or whitespace-only feedback
    df = df[df["feedback"].notna()].copy()
    df = df[df["feedback"].astype(str).str.strip() != ""]

    # Remove duplicate records
    df = df.drop_duplicates()

    # Clean feedback text
    df["cleaned_feedback"] = df["feedback"].apply(clean_text)

    # Remove records where cleaned feedback is empty
    df = df[df["cleaned_feedback"] != ""]

    return df.reset_index(drop=True)
