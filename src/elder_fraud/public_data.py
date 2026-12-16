"""Loader and validator for the cited public-aggregates table.

The table (``data/public_aggregates.csv``, built by
``scripts/build_public_aggregates.py``) contains only figures transcribed
from named FTC / FBI IC3 publications, each with its source URL and access
date.  This module refuses to load a table that breaks the citation or
schema rules, so analysis code can assume every number it touches is
traceable to a published source.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

import pandas as pd

REQUIRED_COLUMNS = [
    "source", "report", "reference_year", "population", "category", "metric",
    "value", "unit", "precision", "url", "access_date", "notes",
]

KNOWN_SOURCES = {
    "FBI Internet Crime Complaint Center (IC3)",
    "Federal Trade Commission (FTC)",
}

KNOWN_PRECISIONS = {
    "exact",
    "rounded",
    "rounded_to_nearest_million",
    "approximate_rounded",
    "approximate_lower_bound",
}

# Metrics whose value is a share/rate and must lie in [0, 1].
SHARE_METRICS = {
    "share_of_reported_losses",
    "share_reporting_a_loss",
    "reporting_rate",
    "reporting_rate_to_government_or_bbb",
}


class PublicDataError(ValueError):
    """Raised when the public-aggregates table fails validation."""


def default_data_path() -> Path:
    """Path to the in-repo aggregates table."""
    return Path(__file__).resolve().parents[2] / "data" / "public_aggregates.csv"


def validate_public_aggregates(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate schema, citations, and basic numeric sanity.

    Returns the frame (sorted) on success; raises :class:`PublicDataError`
    listing every problem found otherwise.
    """
    problems: list[str] = []

    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise PublicDataError(f"missing columns: {missing}")
    if frame.empty:
        raise PublicDataError("table is empty")

    for column in ("source", "report", "population", "category", "metric",
                   "unit", "precision", "url", "access_date"):
        blank = frame[column].isna() | (frame[column].astype(str).str.strip() == "")
        if blank.any():
            problems.append(f"blank {column} in rows {list(frame.index[blank])}")

    unknown_sources = set(frame["source"]) - KNOWN_SOURCES
    if unknown_sources:
        problems.append(f"unknown sources: {sorted(unknown_sources)}")
    unknown_precisions = set(frame["precision"]) - KNOWN_PRECISIONS
    if unknown_precisions:
        problems.append(f"unknown precision labels: {sorted(unknown_precisions)}")

    for url in frame["url"].dropna().unique():
        parsed = urlparse(str(url))
        if parsed.scheme != "https" or not parsed.netloc.endswith(
            ("ftc.gov", "ic3.gov")
        ):
            problems.append(f"citation URL is not an FTC/IC3 https URL: {url}")

    access_dates = pd.to_datetime(frame["access_date"], errors="coerce")
    if access_dates.isna().any():
        problems.append("unparseable access_date values present")

    years = pd.to_numeric(frame["reference_year"], errors="coerce")
    if years.isna().any() or not years.between(2015, 2026).all():
        problems.append("reference_year outside the expected 2015-2026 range")

    values = pd.to_numeric(frame["value"], errors="coerce")
    if values.isna().any():
        problems.append("non-numeric value present")
    if (values < 0).any():
        problems.append("negative value present")
    share_rows = frame["metric"].isin(SHARE_METRICS)
    if share_rows.any() and not values[share_rows].between(0, 1).all():
        problems.append("share/rate metric outside [0, 1]")

    key = ["source", "reference_year", "population", "category", "metric"]
    duplicated = frame.duplicated(subset=key, keep=False)
    if duplicated.any():
        problems.append(
            "duplicate (source, year, population, category, metric) rows: "
            f"{frame.loc[duplicated, key].values.tolist()}"
        )

    # Within each source/population/category/metric series, years must be
    # strictly increasing once sorted (no repeated or out-of-order years).
    for _, group in frame.groupby(
        ["source", "population", "category", "metric"], sort=False
    ):
        group_years = sorted(group["reference_year"].astype(int))
        if group_years != sorted(set(group_years)):
            problems.append(f"non-monotonic years in series {group_years}")

    if problems:
        raise PublicDataError("; ".join(problems))

    out = frame.copy()
    out["reference_year"] = out["reference_year"].astype(int)
    out["value"] = pd.to_numeric(out["value"])
    return out.sort_values(
        ["source", "reference_year", "population", "category", "metric"]
    ).reset_index(drop=True)


def load_public_aggregates(path: str | Path | None = None) -> pd.DataFrame:
    """Load and validate the public-aggregates table."""
    csv_path = Path(path) if path is not None else default_data_path()
    frame = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    frame["reference_year"] = pd.to_numeric(frame["reference_year"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    # Empty strings (from keep_default_na=False) count as missing for the
    # citation checks; notes may legitimately be empty.
    for column in REQUIRED_COLUMNS:
        if column != "notes":
            frame[column] = frame[column].replace("", pd.NA)
    return validate_public_aggregates(frame)


def select(
    frame: pd.DataFrame,
    *,
    source_contains: str | None = None,
    population: str | None = None,
    category: str | None = None,
    metric: str | None = None,
    year: int | None = None,
) -> pd.DataFrame:
    """Filter the aggregates table by exact field values (substring for source)."""
    out = frame
    if source_contains is not None:
        out = out[out["source"].str.contains(source_contains, regex=False)]
    if population is not None:
        out = out[out["population"] == population]
    if category is not None:
        out = out[out["category"] == category]
    if metric is not None:
        out = out[out["metric"] == metric]
    if year is not None:
        out = out[out["reference_year"] == year]
    return out.reset_index(drop=True)


def single_value(frame: pd.DataFrame, **filters: object) -> float:
    """Return the unique value matching ``filters`` or raise."""
    rows = select(frame, **filters)  # type: ignore[arg-type]
    if len(rows) != 1:
        raise PublicDataError(
            f"expected exactly one row for {filters}, found {len(rows)}"
        )
    return float(rows.iloc[0]["value"])
