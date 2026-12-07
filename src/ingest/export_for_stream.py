"""Export replay inputs for the Java streaming layer as JSON lines (see docs/schemas.md).

Writes ``data/processed/nta_equity.jsonl``, ``complaints_replay[_<dataset>].jsonl`` and
``p_report_<dataset>.json`` (reporting-rate estimates read by the dispatch service).

    uv run python -m ingest.export_for_stream [--dataset real|synthetic]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from common.config import data_path
from evaluate.datasets import RunData, real, synthetic


def write_equity(equity: pd.DataFrame, path: Path) -> None:
    cols = ["nta_code", "nta_name", "borough", "households", "renter_households", "median_income",
            "income_quartile"]
    df = equity[cols].copy()
    df["income_quartile"] = df["income_quartile"].astype("Int64")
    with path.open("w", encoding="utf-8") as f:
        for rec in df.to_dict(orient="records"):
            f.write(json.dumps({k: (None if pd.isna(v) else v) for k, v in rec.items()}) + "\n")


def write_complaints(run: RunData, path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        for ts, nta, key, uk in zip(run.reports["ts_ms"], run.reports["nta_code"], run.reports["incident_key"],
                                    run.reports["unique_key"], strict=True):
            f.write(json.dumps({"event_type": "REPORT", "ts_ms": int(ts), "unique_key": str(uk),
                                "nta_code": nta, "incident_key": key}) + "\n")


def export(run: RunData) -> dict[str, Path]:
    paths = {
        "equity": data_path("processed", "nta_equity.jsonl"),
        "complaints": data_path("processed", f"complaints_replay_{run.name}.jsonl"),
        "p_report": data_path("processed", f"p_report_{run.name}.json"),
    }
    write_equity(run.equity, paths["equity"])
    write_complaints(run, paths["complaints"])
    paths["p_report"].write_text(json.dumps(run.p_report), encoding="utf-8")
    return paths


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", choices=["real", "synthetic"], default="real")
    args = ap.parse_args()
    run = real() if args.dataset == "real" else synthetic()
    for k, p in export(run).items():
        print(f"{k:>10}: {p}")
    print(f"{len(run.reports):,} reports")


if __name__ == "__main__":
    main()
