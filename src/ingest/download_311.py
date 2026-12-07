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
    """SoQL filter for ``created_date`` in ``[start, end)``."""
    return (
        f"complaint_type = '{complaint_type}' AND agency = '{agency}' "
        f"AND created_date >= '{start}T00:00:00' AND created_date < '{end}T00:00:00'"
    )


def date_chunks(start: str, end: str, days: int) -> list[tuple[str, str]]:
    """``[start, end)`` cut into consecutive ``days``-long pieces (the last one may be shorter)."""
    edges = list(pd.date_range(start, end, freq=f"{days}D", inclusive="left").strftime("%Y-%m-%d")) + [end]
    return list(zip(edges[:-1], edges[1:], strict=True))


def download_season(client: SocrataClient, name: str, start: str, end: str) -> pd.DataFrame:
    cfg = load_config()
    c = cfg["complaints"]
    pages: list[pd.DataFrame] = []
    cache = data_path("raw", "heat_311_chunks")
    cache.mkdir(parents=True, exist_ok=True)
    # one query per chunk: a whole season sorted by unique_key is too slow for the server (HTTP 503).
    # Finished chunks are cached, so an interrupted download resumes where it stopped.
    for lo, hi in date_chunks(start, end, cfg["socrata"]["chunk_days"]):
        path = cache / f"{lo}_{hi}.parquet"
        if path.exists():
            pages.append(pd.read_parquet(path))
            continue
        chunk = [pd.DataFrame.from_records(page) for page in client.iter_rows(
            cfg["socrata"]["datasets"]["complaints_311"],
            select=c["columns"],
            where=season_where(c["complaint_type"], c["agency"], lo, hi),
            order="unique_key",  # stable order for offset paging
        )]
        df = pd.concat(chunk, ignore_index=True) if chunk else pd.DataFrame(columns=c["columns"])
        df.astype("string").to_parquet(path, index=False)
        pages.append(df)
        log.info("season %s: %d rows up to %s", name, sum(len(p) for p in pages), hi)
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
