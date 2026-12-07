"""Group repeat reports into incidents.

An *incident* is a chain of reports about the same building (``incident_key``) in which
consecutive reports are at most ``gap_days`` apart. Repeat reports within an incident are
the signal the under-reporting estimator uses.
"""

from __future__ import annotations

import pandas as pd


def building_key(df: pd.DataFrame) -> pd.Series:
    """BBL when available, else a normalised ``borough|address`` string."""
    addr = (df["borough"].fillna("").str.upper().str.strip() + "|"
            + df["incident_address"].fillna("").str.upper().str.replace(r"\s+", " ", regex=True).str.strip())
    return df["bbl"].astype("string").fillna("A:" + addr)


def assign_incidents(df: pd.DataFrame, gap_days: float) -> pd.DataFrame:
    """Add ``incident_key`` (building) and ``incident_id`` (int) columns; returns a sorted copy."""
    out = df.copy()
    out["incident_key"] = building_key(out)
    out = out.sort_values(["incident_key", "created_date"]).reset_index(drop=True)
    gap = out.groupby("incident_key")["created_date"].diff()
    new = gap.isna() | (gap > pd.Timedelta(days=gap_days))
    out["incident_id"] = new.cumsum().astype("int64") - 1
    return out
