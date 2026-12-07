"""Build the NTA equity table and attach NTAs to complaints.

Steps
1. Download 2020 NTA boundaries and the 2020 tract -> NTA equivalency (NYC Open Data).
2. Pull ACS 5-year median household income (B19013) and tenure (B25003) by tract
   for the five NYC counties.
3. Aggregate tracts to NTAs: households and renter households are summed; median income
   is the household-weighted mean of tract medians (an approximation — medians do not
   aggregate exactly).
4. Assign income quartiles (1 = lowest) among residential NTAs.
5. Spatially join complaints (lat/lon) to NTA polygons.

Outputs (data/processed): ``nta_equity.parquet``, ``nta_boundaries.geojson``,
``heat_311_nta.parquet``; figure ``figures/nta_income_quartiles.png``.

    uv run python -m ingest.build_nta_equity
"""

from __future__ import annotations

import io
import logging

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from matplotlib.patches import Patch

from common.config import data_path, load_config, secret
from common.plotting import EXCLUDED, QUARTILE_COLORS, QUARTILE_LABELS, set_style
from common.socrata import SocrataClient

log = logging.getLogger(__name__)
ACS_MISSING = -666666666  # Census sentinel values are large negatives


def load_nta_boundaries(client: SocrataClient) -> gpd.GeoDataFrame:
    ds = load_config()["socrata"]["datasets"]["nta_boundaries"]
    gdf = gpd.read_file(io.BytesIO(client.fetch_geojson(ds)))
    gdf = gdf.rename(columns={"nta2020": "nta_code", "ntaname": "nta_name", "boroname": "borough"})
    return gdf[["nta_code", "nta_name", "borough", "ntatype", "geometry"]].set_crs(4326, allow_override=True)


def load_equivalency(client: SocrataClient) -> pd.DataFrame:
    ds = load_config()["socrata"]["datasets"]["tract_nta_equivalency"]
    rows = [r for page in client.iter_rows(ds, select=["geoid", "ntacode"]) for r in page]
    return pd.DataFrame(rows).rename(columns={"ntacode": "nta_code"})


def _acs_from_api(c: dict, key: str) -> pd.DataFrame:
    """Tract rows from the Census Data API (needs a key); columns geoid + API variable codes."""
    url = f"https://api.census.gov/data/{c['year']}/{c['dataset']}"
    frames = []
    for county in c["county_fips"]:
        params = {
            "get": ",".join(c["variables"].values()),
            "for": "tract:*",
            "in": [f"state:{c['state_fips']}", f"county:{county}"],
            "key": key,
        }
        resp = requests.get(url, params=params, timeout=120)
        resp.raise_for_status()
        header, *rows = resp.json()
        frames.append(pd.DataFrame(rows, columns=header))
    df = pd.concat(frames, ignore_index=True)
    df["geoid"] = df["state"] + df["county"] + df["tract"]
    return df


def _acs_from_summary_files(c: dict) -> pd.DataFrame:
    """Same rows from the keyless table-based ACS summary files (one pipe-separated file per table).

    API code ``B19013_001E`` is column ``B19013_E001`` of table file ``b19013``.
    """
    prefixes = tuple(f"1400000US{c['state_fips']}{county}" for county in c["county_fips"])
    tables: dict[str, list[str]] = {}
    for code in c["variables"].values():
        tables.setdefault(code.split("_")[0], []).append(code)
    df: pd.DataFrame | None = None
    for table, codes in tables.items():
        url = c["summary_file_url"].format(year=c["year"], table=table.lower())
        log.info("downloading %s", url)
        resp = requests.get(url, timeout=300)
        resp.raise_for_status()
        t = pd.read_csv(io.StringIO(resp.text), sep="|", dtype=str)
        t = t[t["GEO_ID"].str.startswith(prefixes)]
        cols = {f"{code.split('_')[0]}_E{code.split('_')[1][:-1]}": code for code in codes}
        t = t[["GEO_ID", *cols]].rename(columns=cols)
        df = t if df is None else df.merge(t, on="GEO_ID", how="outer", validate="one_to_one")
    assert df is not None
    df["geoid"] = df.pop("GEO_ID").str.removeprefix("1400000US")
    return df


def load_acs_tracts() -> pd.DataFrame:
    c = load_config()["census"]
    var = c["variables"]
    key = secret("CENSUS_API_KEY", required=False)
    df = _acs_from_api(c, key) if key else _acs_from_summary_files(c)
    out = pd.DataFrame({"geoid": df["geoid"]})
    for name, code in var.items():
        v = pd.to_numeric(df[code], errors="coerce")
        out[name] = v.where(v >= 0)  # negative sentinels -> NaN
    return out


def aggregate_to_nta(acs: pd.DataFrame, equiv: pd.DataFrame) -> pd.DataFrame:
    df = equiv.merge(acs, on="geoid", how="left", validate="one_to_one")
    df["inc_x_hh"] = df["median_income"] * df["households"]
    df["hh_with_inc"] = df["households"].where(df["median_income"].notna())
    g = df.groupby("nta_code")
    agg = pd.DataFrame({
        "households": g["households"].sum(min_count=1),
        "renter_households": g["renter_households"].sum(min_count=1),
        "n_tracts": g.size(),
        "median_income": g["inc_x_hh"].sum(min_count=1) / g["hh_with_inc"].sum(min_count=1),
    })
    agg["renter_share"] = agg["renter_households"] / agg["households"]
    return agg.reset_index()


def assign_quartiles(nta: pd.DataFrame, n: int, min_households: float) -> pd.Series:
    eligible = (nta["ntatype"] == "0") & (nta["households"] >= min_households) & nta["median_income"].notna()
    q = pd.Series(pd.NA, index=nta.index, dtype="Int64")
    q[eligible] = pd.qcut(nta.loc[eligible, "median_income"], n, labels=range(1, n + 1)).astype(int)
    return q


def join_complaints(complaints: pd.DataFrame, ntas: gpd.GeoDataFrame) -> pd.DataFrame:
    has_loc = complaints["latitude"].notna() & complaints["longitude"].notna()
    pts = gpd.GeoDataFrame(
        complaints.loc[has_loc, ["unique_key"]],
        geometry=gpd.points_from_xy(complaints.loc[has_loc, "longitude"], complaints.loc[has_loc, "latitude"]),
        crs=4326,
    )
    epsg = load_config()["equity"]["crs_projected"]
    pts, polys = pts.to_crs(epsg), ntas[["nta_code", "geometry"]].to_crs(epsg)
    joined = gpd.sjoin(pts, polys, how="left", predicate="within")
    # points on borders / just off the coast: fall back to nearest polygon within 200 ft
    miss = joined["nta_code"].isna()
    if miss.any():
        near = gpd.sjoin_nearest(pts[miss.values], polys, how="left", max_distance=200)
        near = near[~near.index.duplicated()]
        joined.loc[miss, "nta_code"] = near["nta_code"]
    joined = joined[~joined.index.duplicated()]
    out = complaints.copy()
    out["nta_code"] = joined["nta_code"].reindex(out.index).astype("string")
    return out


def plot_quartiles(gdf: gpd.GeoDataFrame, path: str) -> None:
    set_style()
    fig, ax = plt.subplots(figsize=(8, 8))
    gdf.plot(ax=ax, color=EXCLUDED, edgecolor="white", linewidth=0.3)
    for q, col in QUARTILE_COLORS.items():
        sub = gdf[gdf["income_quartile"] == q]
        sub.plot(ax=ax, color=col, edgecolor="white", linewidth=0.3)
    handles = [Patch(color=c, label=QUARTILE_LABELS[q]) for q, c in QUARTILE_COLORS.items()]
    handles.append(Patch(color=EXCLUDED, label="Non-residential / excluded"))
    ax.legend(handles=handles, loc="upper left", frameon=False, title="Median household income")
    ax.set_title("NYC 2020 NTAs by household income quartile (ACS 2020–2024)")
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()
    client = SocrataClient()

    ntas = load_nta_boundaries(client)
    equiv = load_equivalency(client)
    acs = load_acs_tracts()
    log.info("NTAs=%d tracts(equiv)=%d tracts(ACS)=%d", len(ntas), len(equiv), len(acs))
    unmatched = set(equiv["geoid"]) - set(acs["geoid"])
    if unmatched:
        log.warning("%d equivalency tracts missing from ACS", len(unmatched))

    agg = aggregate_to_nta(acs, equiv)
    nta = ntas.drop(columns="geometry").merge(agg, on="nta_code", how="left")
    eq = cfg["equity"]
    nta["income_quartile"] = assign_quartiles(nta, eq["n_quartiles"], eq["min_households"])
    nta.to_parquet(data_path("processed", "nta_equity.parquet"), index=False)

    gdf = ntas.merge(nta[["nta_code", "median_income", "income_quartile"]], on="nta_code")
    gdf.to_file(data_path("processed", "nta_boundaries.geojson"), driver="GeoJSON")
    plot_quartiles(gdf, str(data_path("figures", "nta_income_quartiles.png")))

    complaints = pd.read_parquet(data_path("processed", "heat_311.parquet"))
    joined = join_complaints(complaints, ntas)
    joined = joined.merge(nta[["nta_code", "income_quartile"]], on="nta_code", how="left")
    joined.to_parquet(data_path("processed", "heat_311_nta.parquet"), index=False)

    print("\nNTA quartile summary:")
    print(nta.groupby("income_quartile", dropna=False).agg(
        ntas=("nta_code", "size"), households=("households", "sum"),
        renter_households=("renter_households", "sum"),
        income_min=("median_income", "min"), income_max=("median_income", "max"),
    ).round(0).to_string())
    print(f"\ncomplaints with NTA: {joined['nta_code'].notna().mean():.2%}; "
          f"in a quartiled NTA: {joined['income_quartile'].notna().mean():.2%}")
    print(np.round(joined.groupby("income_quartile", dropna=False).size() / len(joined), 3).to_string())


if __name__ == "__main__":
    main()
