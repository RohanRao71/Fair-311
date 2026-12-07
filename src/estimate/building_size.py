"""Real-data check: how much of the repeat-call signal is building size?

The repeat-report estimator reads a high number of reports per incident as a high reporting
probability. Larger buildings have more tenants who can call, so they produce more repeat
reports for the same reporting propensity. Low-income NTAs have larger buildings. This module
pulls residential unit counts from PLUTO for every building with a heat complaint and fits the
same zero-truncated Poisson model **within building-size bands**, per income quartile:

* ``p_raw``: one fit per quartile, all buildings pooled (what the dispatcher uses, up to pooling);
* ``p_band``: one fit per quartile x size band;
* ``p_standardised``: the band estimates averaged with the *city-wide* band mix, i.e. the
  reporting probability each quartile would show if it had the same buildings as the city.

If the income gradient in ``p_raw`` shrinks in ``p_standardised``, building size explains that
part of it.

    uv run python -m estimate.building_size

Output: ``results/building_size_check.csv`` (and the PLUTO cache ``data/raw/pluto_units.parquet``).
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from common.config import data_path, load_config
from common.incidents import assign_incidents
from common.socrata import SocrataClient
from estimate.underreporting import fit_zt_poisson

log = logging.getLogger(__name__)


def pluto_units(bbls: list[str], client: SocrataClient, batch: int) -> pd.DataFrame:
    """Residential units per BBL from PLUTO; cached, and only missing BBLs are fetched."""
    cfg = load_config()
    path = data_path("raw", "pluto_units.parquet")
    have = pd.read_parquet(path) if path.exists() else pd.DataFrame({"bbl": pd.Series(dtype="string"),
                                                                       "unitsres": pd.Series(dtype=float)})
    todo = sorted(set(bbls) - set(have["bbl"]))
    for i in range(0, len(todo), batch):
        part = [b for b in todo[i:i + batch] if b.isdigit()]
        if not part:
            continue
        rows = [r for page in client.iter_rows(cfg["socrata"]["datasets"]["pluto"], select=["bbl", "unitsres"],
                                               where=f"bbl in ({','.join(part)})") for r in page]
        got = pd.DataFrame(rows, columns=["bbl", "unitsres"])
        got["bbl"] = got["bbl"].astype(str).str.split(".").str[0]
        # BBLs PLUTO does not know are stored as NaN so they are not fetched again
        got = pd.DataFrame({"bbl": part}).merge(got, on="bbl", how="left")
        have = pd.concat([have, got.astype({"bbl": "string", "unitsres": float})], ignore_index=True)
        have.to_parquet(path, index=False)
        log.info("PLUTO: %d / %d BBLs", min(i + batch, len(todo)), len(todo))
    return have


def _p(n: pd.Series, kmax: int, min_mu: float) -> float:
    """Zero-truncated Poisson reporting probability of a set of incident report counts."""
    if n.empty:
        return float("nan")
    hist = np.bincount(n.clip(upper=kmax).to_numpy(), minlength=kmax + 1)[1:].astype(float)
    mu = fit_zt_poisson(hist[None, :], np.arange(1, kmax + 1, dtype=float), min_mu)[0]
    return float(-np.expm1(-mu))


def check(incidents: pd.DataFrame, bands: list[float], kmax: int, min_mu: float) -> pd.DataFrame:
    """One row per income quartile: raw, per-band and band-standardised reporting probabilities."""
    inc = incidents.dropna(subset=["unitsres", "income_quartile"])
    inc = inc[inc["unitsres"] >= 1].copy()
    labels = [f"{int(lo)}-{int(hi) - 1}" if np.isfinite(hi) else f"{int(lo)}+"
              for lo, hi in zip(bands[:-1], bands[1:], strict=True)]
    inc["band"] = pd.cut(inc["unitsres"], bands, right=False, labels=labels)
    city_mix = inc["band"].value_counts(normalize=True)
    rows = []
    for q, g in inc.groupby("income_quartile"):
        row: dict[str, object] = {"income_quartile": int(q), "incidents": len(g),
                                  "median_units": float(g["unitsres"].median()),
                                  "reports_per_incident": float(g["n"].mean()), "p_raw": _p(g["n"], kmax, min_mu)}
        std = 0.0
        for b in labels:
            gb = g[g["band"] == b]
            pb = _p(gb["n"], kmax, min_mu)
            row[f"share_{b}"] = len(gb) / len(g)
            row[f"p_band_{b}"] = pb
            std += city_mix.get(b, 0.0) * (pb if np.isfinite(pb) else 0.0)
        row["p_standardised"] = std
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()
    bcfg, est = cfg["estimate"]["building_size"], cfg["estimate"]
    reports = pd.read_parquet(data_path("processed", "heat_311_nta.parquet"))
    reports = reports[reports["season"] == cfg["experiments"]["season"]]
    inc = assign_incidents(reports, est["incident_gap_days"]).groupby("incident_id").agg(
        bbl=("bbl", "first"), nta_code=("nta_code", "first"), income_quartile=("income_quartile", "first"),
        n=("nta_code", "size"))
    inc = inc[inc["bbl"].notna()]
    units = pluto_units(inc["bbl"].astype(str).unique().tolist(), SocrataClient(), bcfg["batch"])
    inc = inc.assign(bbl=inc["bbl"].astype(str)).merge(units.astype({"bbl": str}), on="bbl", how="left")
    log.info("incidents with PLUTO units: %.1f%%", 100 * inc["unitsres"].notna().mean())
    res = check(inc, [float(b) for b in bcfg["bands"]] + [np.inf], int(est["max_reports_per_incident"]),
                float(est["min_mu"]))
    res.to_csv(data_path("results", "building_size_check.csv"), index=False)
    print(res.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
