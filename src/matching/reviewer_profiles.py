from dataclasses import dataclass
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROFILE_PATH = PROJECT_ROOT / "data" / "reviewers" / "reviewer_profiles.csv"
REQUIRED_COLUMNS = {
    "reviewer_id",
    "preferred_categories",
    "fit_preferences",
    "fabric_preferences",
    "previous_feedback_history",
    "relevant_testing_experience",
}


@dataclass(frozen=True)
class ReviewerProfile:
    reviewer_id: str
    preferred_categories: list[str]
    fit_preferences: list[str]
    fabric_preferences: list[str]
    previous_feedback_history: str
    relevant_testing_experience: int


def _split_preferences(value):
    if pd.isna(value):
        return []
    return [
        preference.strip()
        for preference in str(value).split(";")
        if preference.strip()
    ]


def load_reviewer_profiles(path=DEFAULT_PROFILE_PATH):
    profiles_df = pd.read_csv(path)
    missing_columns = REQUIRED_COLUMNS - set(profiles_df.columns)
    if missing_columns:
        raise ValueError(
            "Reviewer profile CSV is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
    if profiles_df.empty:
        raise ValueError("Reviewer profile CSV contains no profiles")

    profiles_df["reviewer_id"] = profiles_df["reviewer_id"].fillna("").astype(str).str.strip()
    if (profiles_df["reviewer_id"] == "").any():
        raise ValueError("Reviewer profile contains an empty reviewer_id")
    if profiles_df["reviewer_id"].duplicated().any():
        raise ValueError("Reviewer profile CSV contains duplicate reviewer_id values")

    experience = pd.to_numeric(
        profiles_df["relevant_testing_experience"], errors="coerce"
    )
    if (
        experience.isna().any()
        or (experience < 0).any()
        or (experience % 1 != 0).any()
    ):
        raise ValueError(
            "Relevant testing experience must be a non-negative whole number"
        )

    profiles = []
    for row_index, row in profiles_df.iterrows():
        profiles.append(
            ReviewerProfile(
                reviewer_id=row["reviewer_id"],
                preferred_categories=_split_preferences(row["preferred_categories"]),
                fit_preferences=_split_preferences(row["fit_preferences"]),
                fabric_preferences=_split_preferences(row["fabric_preferences"]),
                previous_feedback_history=(
                    "" if pd.isna(row["previous_feedback_history"])
                    else str(row["previous_feedback_history"]).strip()
                ),
                relevant_testing_experience=int(experience.iloc[row_index]),
            )
        )
    return profiles


def history_mentions(history, value):
    if not history or not value:
        return False
    return re.search(
        r"\b" + re.escape(value.strip()) + r"\b",
        history,
        flags=re.IGNORECASE,
    ) is not None
