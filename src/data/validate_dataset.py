
import pandas as pd

REQUIRED_COLUMNS = ["feedback"]
COLUMN_ALIASES = {
    "feedback": ("review text",),
    "category": ("class name",),
}


def _normalize_columns(df):
    normalized_columns = {
        column.strip().casefold(): column
        for column in df.columns
        if isinstance(column, str)
    }
    rename_columns = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        if canonical in df.columns:
            continue
        source = normalized_columns.get(canonical)
        if source is None:
            source = next(
                (
                    normalized_columns[alias]
                    for alias in aliases
                    if alias in normalized_columns
                ),
                None,
            )
        if source is not None and source != canonical:
            rename_columns[source] = canonical

    return df.rename(columns=rename_columns)


def validate_dataframe(df):
    if not isinstance(df, pd.DataFrame):
        return False, "Invalid CSV data", None

    if df.empty:
        return False, "CSV file is empty", None

    df = _normalize_columns(df)
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in df.columns
    ]
    if missing_columns:
        return False, "Missing required feedback column", None

    df = df[df["feedback"].notna()].copy()
    df = df[df["feedback"].astype(str).str.strip() != ""]

    if df.empty:
        return False, "No valid feedback found", None

    df = df.drop_duplicates()

    return True, "Dataset validated successfully", df


def validate_csv(file_path):

    try:
        df = pd.read_csv(file_path)
        return validate_dataframe(df)

    except Exception as e:
        return False, str(e), None

if __name__ == "__main__":

    valid, message, df = validate_csv(
        "data/raw/sample_feedback.csv"
    )

    print(message)

    if valid:
        print("\nDataset preview:")
        print(df.head())

        print("\nTotal records:", len(df))
        print("\nColumns:", df.columns.tolist())