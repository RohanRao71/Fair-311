"""Precompute offline demo traces: the demo week replayed under every policy, as UI frames.

    uv run python -m dashboard.traces

Writes ``results/demo/``: ``index.json`` (datasets, policies, window), one
``<dataset>/<policy_key>.json`` per policy (frames from the measured week; the warm-up week is
replayed but not shown), and ``nta.geojson`` (simplified NTA polygons with quartiles). These
files are committed so the offline mode works without data, Kafka or Docker.
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Any

import geopandas as gpd

from common.config import data_path, load_config
from dashboard.frames import FrameBuilder
from evaluate.datasets import RunData
from evaluate.run_experiments import PolicySpec, capacity, default_setting, demo_data, policy_grid
from evaluate.simulator import simulate
from optimize.dispatch_lp import DispatchParams, dispatch

log = logging.getLogger(__name__)
HOUR_MS = 3_600_000
DATASETS = ("real", "synthetic")
GEO_TOLERANCE_DEG = 0.0004  # ~40 m: keeps the map recognisable at ~10% of the file size


def demo_dir() -> Path:
    d = data_path("results", "demo")
    d.mkdir(parents=True, exist_ok=True)
    return d


def lookups(run: RunData) -> tuple[dict[str, int | None], dict[str, float | None], dict[str, str]]:
    """NTA code -> income quartile, renter households, name."""
    q = {c: v[0] for c, v in run.equity_map.items()}
    rh = {c: v[1] for c, v in run.equity_map.items()}
    names = dict(zip(run.equity["nta_code"], run.equity["nta_name"], strict=True))
    return q, rh, names


def baseline_params(cfg: dict[str, Any]) -> DispatchParams:
    return DispatchParams.from_config(cfg, policy="efficiency_lp", demand_source="raw",
                                      capacity=capacity(cfg, default_setting(cfg)))


def trace(run: RunData, spec: PolicySpec, cfg: dict[str, Any]) -> list[dict[str, Any]]:
    setting = default_setting(cfg)
    params = DispatchParams.from_config(cfg, policy=spec.policy, demand_source=spec.demand, epsilon=spec.epsilon,
                                        capacity=capacity(cfg, setting))
    base = baseline_params(cfg)
    p_report = run.p_report if spec.demand == "corrected" else None
    q, rh, names = lookups(run)
    builder = FrameBuilder(spec.label, spec.key, cfg["experiments"]["sla_hours"], q, rh, names)
    start, _ = run.metric_bounds
    frames: list[dict[str, Any]] = []

    def policy(req: dict[str, Any]) -> dict[str, Any]:
        a = dispatch(req, params, p_report)
        if req["cycle_ts_ms"] >= start:  # warm-up cycles shape the backlog but are not shown
            b = None if spec.policy == "efficiency_lp" else dispatch(req, base)
            frames.append(builder.add(req, a, b))
        return a

    simulate(run.events(), policy, spec.run_id(run.name), setting.cycle_hours * HOUR_MS, run.equity_map)
    return frames


def write_geojson(path: Path) -> None:
    g = gpd.read_file(data_path("processed", "nta_boundaries.geojson"))
    g = g[["nta_code", "nta_name", "borough", "income_quartile", "geometry"]].copy()
    g["geometry"] = g.geometry.simplify(GEO_TOLERANCE_DEG, preserve_topology=True)
    g["income_quartile"] = g["income_quartile"].astype("Int64")
    path.write_text(g.to_json(drop_id=True, to_wgs84=True), encoding="utf-8")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("estimate.underreporting").setLevel(logging.ERROR)
    cfg = load_config()
    out = demo_dir()
    specs = policy_grid(cfg["experiments"]["epsilons"], maxmin=False)
    index: dict[str, Any] = {"datasets": {}, "policies": [{"key": s.key, "label": s.label, "letter": s.letter,
                                                            "policy": s.policy, "demand": s.demand,
                                                            "epsilon": s.epsilon} for s in specs],
                             "epsilons": cfg["experiments"]["epsilons"],
                             "sla_hours": cfg["experiments"]["sla_hours"],
                             "demo": cfg["experiments"]["demo"], "cycle_hours": cfg["stream"]["cycle_hours"]}
    for ds in DATASETS:
        run = demo_data(ds)
        (out / ds).mkdir(exist_ok=True)
        for spec in specs:
            frames = trace(run, spec, cfg)
            (out / ds / f"{spec.key}.json").write_text(
                json.dumps({"dataset": ds, "policy_key": spec.key, "label": spec.label, "frames": frames},
                           separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
            log.info("%s %-36s %d frames", ds, spec.label, len(frames))
        index["datasets"][ds] = {"frames": len(frames), "reports": len(run.reports)}
    write_geojson(out / "nta.geojson")
    (out / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    log.info("demo traces in %s", out)


if __name__ == "__main__":
    main()
