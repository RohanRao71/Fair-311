"""Download HPD HEAT/HOT WATER 311 complaints for the configured heating seasons.

Output: ``data/processed/heat_311.parquet`` with the configured columns plus ``season``.

    uv run python -m ingest.download_311
"""

from __future__ import annotations

import logging

import pandas as pd

from common.config import data_path, load_config
from common.socrata import SocrataClient

log = logging.getLogger(__name__)


def season_where(complaint_type: str, agency: str, start: str, end: str) -> str:
    """SoQL filter for one heating season, ``created_date`` in ``[start, end)``."""
    return (
        f"complaint_type = '{complaint_type}' AND agency = '{agency}' "
        f"AND created_date >= '{start}T00:00:00' AND created_date < '{end}T00:00:00'"
    )


def download_season(client: SocrataClient, name: str, start: str, end: str) -> pd.DataFrame:
    cfg = load_config()
    c = cfg["complaints"]
    where = season_where(c["complaint_type"], c["agency"], start, end)
    pages: list[pd.DataFrame] = []
    for page in client.iter_rows(
        cfg["socrata"]["datasets"]["complaints_311"],
        select=c["columns"],
        where=where,
        order="unique_key",  # stable order for offset paging
    ):
        pages.append(pd.DataFrame.from_records(page))
        log.info("season %s: %d rows so far", name, sum(len(p) for p in pages))
    df = pd.concat(pages, ignore_index=True) if pages else pd.DataFrame(columns=c["columns"])
    df["season"] = name
    return df


def clean(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    df = df.reindex(columns=[*columns, "season"])  # sparse fields may be absent from JSON
    for col in ("created_date", "closed_date"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    for col in ("latitude", "longitude"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ("unique_key", "status", "resolution_description", "incident_address", "bbl",
                "borough", "season"):
        df[col] = df[col].astype("string")
    # BBL "0000000000" and blanks are placeholders, not real lots
    df.loc[df["bbl"].str.fullmatch(r"0*", na=False), "bbl"] = pd.NA
    return df.drop_duplicates("unique_key").sort_values("created_date").reset_index(drop=True)


def summarise(df: pd.DataFrame) -> None:
    print(f"\nTotal rows: {len(df):,}")
    print(df.groupby("season").size().rename("rows").to_string())
    print(f"\ncreated_date range: {df['created_date'].min()} -> {df['created_date'].max()}")
    no_loc = df["latitude"].isna() | df["longitude"].isna()
    print(f"missing closed_date: {df['closed_date'].isna().mean():.2%}")
    print(f"missing location:    {no_loc.mean():.2%}")
    print(f"missing BBL:         {df['bbl'].isna().mean():.2%}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()
    client = SocrataClient()
    frames = [
        download_season(client, name, s["start"], s["end"])
        for name, s in cfg["complaints"]["seasons"].items()
    ]
    df = clean(pd.concat(frames, ignore_index=True), cfg["complaints"]["columns"])
    out = data_path("processed", "heat_311.parquet")
    df.to_parquet(out, index=False)
    log.info("wrote %s", out)
    summarise(df)


if __name__ == "__main__":
    main()
