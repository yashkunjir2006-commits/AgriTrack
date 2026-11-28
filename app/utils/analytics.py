
import pandas as pd


def pest_summary(df):
    """Summarize pest reports."""

    if df.empty or "pest" not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby("pest")
        .size()
        .reset_index(name="report_count")
        .sort_values("report_count", ascending=False)
    )


def crop_summary(df):
    """Summarize reports by crop."""

    if df.empty or "crop" not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby("crop")
        .size()
        .reset_index(name="report_count")
    )


def location_summary(df):
    """Summarize reports by location."""

    if df.empty or "location" not in df.columns:
        return pd.DataFrame()

    return (
        df.groupby("location")
        .size()
        .reset_index(name="report_count")
        .sort_values("report_count", ascending=False)
    )
