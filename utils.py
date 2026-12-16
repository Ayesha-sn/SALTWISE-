
import pandas as pd 
from config import SALINITY_LEVELS, ECE_REVIEW_THRESHOLD


def classify_salinity(ece):
    """Classify soil salinity using broad ECe screening bands."""

    if ece < SALINITY_LEVELS["Non-saline"]:
        return "Non-saline"

    elif ece < SALINITY_LEVELS["Very slightly saline"]:
        return "Very slightly saline"

    elif ece < SALINITY_LEVELS["Slightly saline"]:
        return "Slightly saline"

    elif ece < SALINITY_LEVELS["Moderately saline"]:
        return "Moderately saline"

    elif ece < SALINITY_LEVELS["Strongly saline"]:
        return "Strongly saline"

    else:
        return "Very strongly saline"


def add_salinity_classification(df):
    """Add a salinity classification column to a field dataset."""

    df = df.copy()
    df["salinity_level"] = df["ece"].apply(classify_salinity)

    return df


def needs_further_assessment(row):
    drainage = str(row["drainage"]).strip().lower()

    return (
        (pd.notna(row["ece"]) and row["ece"] >= ECE_REVIEW_THRESHOLD)
        or drainage == "poor"
    )