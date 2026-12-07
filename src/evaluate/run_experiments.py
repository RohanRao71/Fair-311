"""Replicated policy comparison: every policy replayed on the same fixed periods.

Policies (``policy_grid``):

* **A** FCFS: city-wide oldest-first, no optimisation ("no intervention");
* **B** efficiency-only LP: the baseline standing in for current practice;
* **C** fairness-constrained LP on observed (raw) demand, for every epsilon;
* **D** fairness-constrained LP on bias-corrected demand, for every epsilon;
* **E** efficiency-only LP on bias-corrected demand (ablation: proactive search without fairness);
* max-min LP on raw and corrected demand (extra).

Replication units: ``experiments.real_windows.n`` fixed 4-week windows of the real 2024-25
season (each with warm-up and drain), and ``experiments.synthetic_seeds`` semi-synthetic seasons
where the true incidents are known. The sensitivity study varies the number of inspectors and
the cycle length for B, C, D and E at one epsilon. The robustness study re-runs B, C, D and E on
semi-synthetic *variants*: other reporting gradients (none, mild, strong, reversed), other proactive
hit rates, and a reporting process the estimator does not assume (``hurdle``).

    uv run python -m evaluate.run_experiments [--backend inprocess|kafka] [--only main sensitivity robustness]
        [--quick] [--workers N] [--plot-only]

Outputs (``results/``): ``runs.csv``, ``quartiles.csv``, ``nta_map.csv``, ``summary.csv``,
``quartile_summary.csv``, ``paired_tests.csv``, ``sensitivity_summary.csv``,
``demo_failure_series.csv``, ``summary.json``, ``tables.md``; figures in ``figures/``.
"""

from __future__ import annotations

import argparse
import copy
import functools
import json
import logging
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any

import pandas as pd

from common.config import data_path, load_config
from evaluate import datasets
from evaluate.datasets import RunData
from evaluate.metrics import compute, failure_series
from evaluate.simulator import SimLog, simulate
from evaluate.stats import paired_vs_baseline, summarise
from optimize.dispatch_lp import DispatchParams, dispatch

log = logging.getLogger(__name__)
HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS


# --------------------------------------------------------------------------- policies
@dataclass(frozen=True)
class PolicySpec:
    policy: str
    demand: str
    epsilon: float | None

    @property
    def key(self) -> str:
        """Stable identifier, e.g. ``fair_lp-corrected-e0.1``."""
        eps = "" if self.epsilon is None else f"-e{self.epsilon:g}"
        return f"{self.policy}-{self.demand}{eps}"

    @property
    def family(self) -> str:
        if self.policy == "fcfs" or (self.policy == "efficiency_lp" and self.demand == "raw"):
            return self.policy
        return f"{self.policy}_{self.demand}"

    @property
    def letter(self) -> str:
        letters = {"fcfs": "A", "efficiency_lp": "B", "fair_lp_raw": "C", "fair_lp_corrected": "D",
                   "efficiency_lp_corrected": "E"}
        return letters.get(self.family, "")

    @property
    def label(self) -> str:
        names = {"fcfs": "FCFS (no optimisation)", "efficiency_lp": "Efficiency-only LP",
                 "fair_lp_raw": "Fair LP, observed demand", "fair_lp_corrected": "Fair LP, corrected demand",
                 "efficiency_lp_corrected": "Efficiency LP, corrected demand",
                 "maxmin_lp_raw": "Max-min LP, observed", "maxmin_lp_corrected": "Max-min LP, corrected"}
        s = names[self.family]
        if self.epsilon is not None:
            s += f" ε={self.epsilon:g}"
        return f"{self.letter}. {s}" if self.letter else s

    def run_id(self, unit: str) -> str:
        return f"{unit}-{self.key}".replace(".", "p")

    @staticmethod
    def parse(key: str) -> PolicySpec:
        policy, demand, *rest = key.split("-")
        return PolicySpec(policy, demand, float(rest[0][1:]) if rest else None)


def policy_grid(epsilons: list[float], maxmin: bool = True) -> list[PolicySpec]:
    specs = [PolicySpec("fcfs", "raw", None), PolicySpec("efficiency_lp", "raw", None)]
    for demand in ("raw", "corrected"):
        specs += [PolicySpec("fair_lp", demand, e) for e in epsilons]
    specs.append(PolicySpec("efficiency_lp", "corrected", None))
    if maxmin:
        specs += [PolicySpec("maxmin_lp", d, None) for d in ("raw", "corrected")]
    return specs


# --------------------------------------------------------------------------- units & tasks
@dataclass(frozen=True)
class Unit:
    dataset: str   # real | synthetic
    index: int     # window index (real) or seed / replicate (synthetic)

    @property
    def id(self) -> str:
        return f"{self.dataset}-{'w' if self.dataset == 'real' else 's'}{self.index}"


@dataclass(frozen=True)
class Setting:
    inspectors: int
    cycle_hours: int


@dataclass(frozen=True)
class Task:
    study: str     # main | sensitivity | robustness
    unit: Unit
    spec: PolicySpec
    setting: Setting
    variant: str = "default"  # see :func:`variant_config`


def variant_config(cfg: dict[str, Any], variant: str) -> dict[str, Any]:
    """Config for a robustness variant: ``default``, ``gradient:<name>`` (reporting probabilities
    by quartile from ``experiments.robustness.gradients``), ``hit:<rate>`` (proactive hit rate, used
    by the LP and by the evaluation alike) or ``scenario:<name>`` (synthetic reporting process)."""
    if variant == "default":
        return cfg
    kind, _, value = variant.partition(":")
    out = copy.deepcopy(cfg)
    if kind == "gradient":
        out["synthetic"]["report_prob_by_quartile"] = list(cfg["experiments"]["robustness"]["gradients"][value])
    elif kind == "hit":
        out["dispatch"]["proactive_hit_rate"] = float(value)
    elif kind == "scenario":
        out["synthetic"]["scenario_for_dispatch"] = value
    else:
        raise ValueError(f"unknown variant {variant!r}")
    return out


def default_setting(cfg: dict[str, Any]) -> Setting:
    return Setting(int(cfg["dispatch"]["inspectors"]), int(cfg["stream"]["cycle_hours"]))


def capacity(cfg: dict[str, Any], setting: Setting) -> int:
    """Inspections per cycle; the per-inspector rate is fixed, so capacity scales with cycle length."""
    per_hour = cfg["dispatch"]["capacity_per_inspector"] / cfg["stream"]["cycle_hours"]
    return round(setting.inspectors * per_hour * setting.cycle_hours)


def build_tasks(cfg: dict[str, Any], studies: list[str], quick: bool = False) -> list[Task]:
    ex = cfg["experiments"]
    n_win = 2 if quick else ex["real_windows"]["n"]
    n_seed = 2 if quick else ex["synthetic_seeds"]
    base = default_setting(cfg)
    tasks: list[Task] = []
    if "main" in studies:
        units = [Unit("real", i) for i in range(n_win)] + [Unit("synthetic", i) for i in range(n_seed)]
        tasks += [Task("main", u, s, base) for u in units for s in policy_grid(ex["epsilons"])]
    if "sensitivity" in studies:
        sens = ex["sensitivity"]
        n_sseed = 2 if quick else sens["synthetic_seeds"]
        units = [Unit("real", i) for i in range(n_win)] + [Unit("synthetic", i) for i in range(n_sseed)]
        e = sens["epsilon"]
        specs = [PolicySpec("efficiency_lp", "raw", None), PolicySpec("fair_lp", "raw", e),
                 PolicySpec("fair_lp", "corrected", e), PolicySpec("efficiency_lp", "corrected", None)]
        settings = {Setting(k, base.cycle_hours) for k in sens["inspectors"]}
        settings |= {Setting(base.inspectors, h) for h in sens["cycle_hours"]}
        settings.discard(base)  # already covered by the main study
        ordered = sorted(settings, key=lambda x: (x.cycle_hours, x.inspectors))
        tasks += [Task("sensitivity", u, s, st) for st in ordered
                  for u in units for s in specs]
    if "robustness" in studies:
        rob = ex["robustness"]
        units = [Unit("synthetic", i) for i in range(2 if quick else rob["synthetic_seeds"])]
        e = rob["epsilon"]
        specs = [PolicySpec("efficiency_lp", "raw", None), PolicySpec("fair_lp", "raw", e),
                 PolicySpec("fair_lp", "corrected", e), PolicySpec("efficiency_lp", "corrected", None)]
        variants = ["default"] + [f"gradient:{g}" for g in rob["gradients"]]
        variants += [f"hit:{h:g}" for h in rob["hit_rates"]] + [f"scenario:{sc}" for sc in rob["scenarios"]]
        tasks += [Task("robustness", u, s, base, v) for v in variants for u in units for s in specs]
    # synthetic seasons are the slow ones: start them first for better load balance; keep a unit's
    # tasks together so worker processes reuse the season they already loaded
    return sorted(tasks, key=lambda t: (t.unit.dataset != "synthetic", t.variant, t.unit.index))


@functools.lru_cache(maxsize=2)  # a season is ~0.5 GB in memory
def _season(dataset: str, replicate: int, variant: str = "default") -> RunData:
    cfg = variant_config(load_config(), variant)
    return datasets.real(cfg) if dataset == "real" else datasets.synthetic(cfg, replicate=replicate)


def unit_data(unit: Unit, variant: str = "default") -> RunData:
    cfg = load_config()
    if unit.dataset == "synthetic":
        # the hit rate does not change the data, so those variants share the default season
        return _season("synthetic", unit.index, "default" if variant.startswith("hit:") else variant)
    w = cfg["experiments"]["real_windows"]
    base = _season("real", 0)
    start, end = datasets.fixed_windows(base, w["n"], w["days"])[unit.index]
    return datasets.window(base, start, end, w["warmup_days"] * DAY_MS, w["drain_days"] * DAY_MS, name=unit.id)


def demo_data(dataset: str) -> RunData:
    """The demo week (``experiments.demo``) of the real season or of synthetic seed 0."""
    d = load_config()["experiments"]["demo"]
    base = _season(dataset, 0)
    start = int(datasets.to_ms(pd.Series([pd.Timestamp(d["start"])])).iloc[0])
    return datasets.window(base, start, start + d["days"] * DAY_MS, d["warmup_days"] * DAY_MS, 0,
                           name=f"demo-{dataset}")


def replay(run: RunData, spec: PolicySpec, setting: Setting, backend: str = "inprocess",
           keep_snapshots: bool = False, cfg: dict[str, Any] | None = None) -> tuple[SimLog, DispatchParams]:
    cfg = cfg or load_config()
    params = DispatchParams.from_config(cfg, policy=spec.policy, demand_source=spec.demand, epsilon=spec.epsilon,
                                        capacity=capacity(cfg, setting))
    p_report = run.p_report if spec.demand == "corrected" else None
    run_id = spec.run_id(run.name)
    if backend == "kafka":
        if setting != default_setting(cfg):
            raise ValueError("the Kafka backend only runs the default setting")
        from evaluate.kafka_runner import run_policy  # needs a broker
        return run_policy(run, params, run_id), params
    return simulate(run.events(), lambda req: dispatch(req, params, p_report), run_id,
                    setting.cycle_hours * HOUR_MS, run.equity_map, keep_snapshots), params


def run_task(task: Task, backend: str) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame]:
    cfg = variant_config(load_config(), task.variant)
    t0 = time.time()
    run = unit_data(task.unit, task.variant)
    sim_log, params = replay(run, task.spec, task.setting, backend, cfg=cfg)
    m = compute(run, sim_log, params.capacity, cfg["dispatch"]["proactive_hit_rate"],
                seed=cfg["synthetic"]["seed"] + task.unit.index, sla_hours=cfg["experiments"]["sla_hours"])
    meta = {"study": task.study, "dataset": task.unit.dataset, "unit": task.unit.id, "policy_key": task.spec.key,
            "label": task.spec.label, "letter": task.spec.letter, "family": task.spec.family,
            "policy": task.spec.policy, "demand": task.spec.demand, "epsilon": task.spec.epsilon,
            "inspectors": task.setting.inspectors, "cycle_hours": task.setting.cycle_hours,
            "capacity": params.capacity, "backend": backend, "variant": task.variant}
    row = {**meta, **m.run, "runtime_s": time.time() - t0}
    return row, m.quartile.assign(**meta), m.nta.assign(**meta) if task.study == "main" else pd.DataFrame()


def _init_worker() -> None:
    logging.basicConfig(level=logging.WARNING)
    logging.getLogger("estimate.underreporting").setLevel(logging.ERROR)


def run_all(tasks: list[Task], backend: str, workers: int) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rows, quarts, ntas = [], [], []
    t0 = time.time()

    def collect(i: int, res: tuple[dict[str, Any], pd.DataFrame, pd.DataFrame]) -> None:
        row, q, n = res
        rows.append(row)
        quarts.append(q)
        ntas.append(n)
        log.info("[%d/%d %.0fs] %-11s %-18s %-12s %-34s K=%d cyc=%dh wait %.1fh sla-fail %.3f",
                 i, len(tasks), time.time() - t0, row["study"], row["variant"], row["unit"], row["label"],
                 row["inspectors"], row["cycle_hours"], row["mean_wait_h"], row["sla_fail_share"])

    if backend == "kafka" or workers <= 1:
        for i, t in enumerate(tasks, 1):
            collect(i, run_task(t, backend))
    else:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker) as pool:
            futures = [pool.submit(run_task, t, backend) for t in tasks]
            for i, f in enumerate(as_completed(futures), 1):
                collect(i, f.result())
    runs = pd.DataFrame(rows).sort_values(["study", "variant", "dataset", "unit", "inspectors", "cycle_hours",
                                           "policy_key"])
    return runs.reset_index(drop=True), pd.concat(quarts, ignore_index=True), pd.concat(ntas, ignore_index=True)


# --------------------------------------------------------------------------- analysis
RUN_METRICS = ["mean_wait_h", "p90_wait_h", "sla_fail_share", "sla_fail_share_worst_q", "sla_fail_share_gap",
               "mean_wait_h_worst_q", "mean_wait_h_gap", "mean_wait_h_ratio", "gini_nta_wait", "utilisation",
               "proactive_inspections", "pof_mean_wait", "true_unresolved_share", "true_unresolved_share_worst_q",
               "true_unresolved_share_gap", "proactive_wasted_share"]
QUARTILE_METRICS = ["mean_wait_h", "p90_wait_h", "sla_fail_share", "inspection_share", "true_unresolved_share"]
SENS_FAMILIES = ["efficiency_lp", "fair_lp_raw", "fair_lp_corrected", "efficiency_lp_corrected"]
GROUP = ["study", "variant", "dataset", "inspectors", "cycle_hours", "policy_key", "label", "letter", "family",
         "demand", "epsilon"]


def add_price_of_fairness(runs: pd.DataFrame, baseline: str) -> pd.DataFrame:
    """Relative increase in mean report wait vs the baseline policy on the same unit and setting."""
    keys = ["study", "variant", "unit", "inspectors", "cycle_hours"]
    base = runs[runs["family"] == baseline].set_index(keys)["mean_wait_h"]
    b = runs.set_index(keys).index.map(base)
    return runs.assign(pof_mean_wait=runs["mean_wait_h"].to_numpy() / b.to_numpy(dtype=float) - 1)


def analyse(runs: pd.DataFrame, quarts: pd.DataFrame, cfg: dict[str, Any]) -> dict[str, pd.DataFrame]:
    ex = cfg["experiments"]
    bs = ex["bootstrap"]
    if "variant" not in runs:  # runs.csv written before robustness variants existed
        runs = runs.assign(variant="default")
    runs = add_price_of_fairness(runs.fillna({"variant": "default"}), ex["baseline"])
    out: dict[str, pd.DataFrame] = {"runs": runs}
    out["summary"] = summarise(runs, GROUP, RUN_METRICS, bs["n_resamples"], bs["level"], bs["seed"])
    q = quarts[quarts["study"] == "main"]
    out["quartile_summary"] = summarise(q, ["dataset", "policy_key", "label", "family", "epsilon",
                                            "income_quartile"],
                                        QUARTILE_METRICS, bs["n_resamples"], bs["level"], bs["seed"])
    tests = []
    for (study, variant, ds, k, h), g in runs.groupby(["study", "variant", "dataset", "inspectors",
                                                       "cycle_hours"]):
        # ``experiments.baseline`` names a policy family; the runs are keyed by family + demand source
        base_keys = g.loc[g["family"] == ex["baseline"], "policy_key"].unique()
        if len(base_keys) != 1:
            raise ValueError(f"expected one baseline run per unit in {study}/{ds}, found {list(base_keys)}")
        t = paired_vs_baseline(g, "unit", "policy_key", str(base_keys[0]), RUN_METRICS, bs["n_resamples"],
                               bs["level"], bs["seed"])
        tests.append(t.assign(study=study, variant=variant, dataset=ds, inspectors=k, cycle_hours=h))
    out["paired_tests"] = pd.concat(tests, ignore_index=True)
    return out


def nta_map(ntas: pd.DataFrame) -> pd.DataFrame:
    """Per NTA and policy, mean over units of the NTA metrics (for the before/after map)."""
    cols = [c for c in ("mean_wait_h", "sla_fail_share", "true_unresolved_share", "inspections") if c in ntas]
    return ntas.groupby(["dataset", "policy_key", "nta_code"])[cols].mean().reset_index()


def demo_series(cfg: dict[str, Any]) -> pd.DataFrame:
    """Per-cycle open / over-SLA backlog in the demo week, baseline vs fair corrected."""
    e = cfg["experiments"]["highlight_epsilon"]
    frames = []
    for ds in ("real", "synthetic"):
        run = demo_data(ds)
        for spec in (PolicySpec("efficiency_lp", "raw", None), PolicySpec("fair_lp", "raw", e),
                     PolicySpec("fair_lp", "corrected", e)):
            sim_log, _ = replay(run, spec, default_setting(cfg))
            s = failure_series(run, sim_log, cfg["experiments"]["sla_hours"])
            lo, _ = run.metric_bounds
            frames.append(s[s["cycle_ts_ms"] >= lo].assign(dataset=ds, policy_key=spec.key, label=spec.label))
    return pd.concat(frames, ignore_index=True)


# --------------------------------------------------------------------------- tables
def _fmt(mean: float, lo: float, hi: float, scale: float = 1.0, digits: int = 1) -> str:
    return f"{mean * scale:.{digits}f} [{lo * scale:.{digits}f}, {hi * scale:.{digits}f}]"


def main_table(summary: pd.DataFrame, tests: pd.DataFrame, cfg: dict[str, Any], dataset: str) -> pd.DataFrame:
    """One row per policy: headline metrics as 'mean [95% CI]' and the paired p vs baseline."""
    s = summary[(summary["study"] == "main") & (summary["dataset"] == dataset)]
    t = tests[(tests["study"] == "main") & (tests["dataset"] == dataset)]
    cols: list[tuple[str, str, float, int]] = [
        ("mean_wait_h", "Mean wait (h)", 1, 1), ("sla_fail_share", "SLA failures (%)", 100, 1),
        ("sla_fail_share_worst_q", "Worst-quartile SLA failures (%)", 100, 1),
        ("sla_fail_share_gap", "Best-worst gap (pp)", 100, 1), ("gini_nta_wait", "Gini (NTA waits)", 1, 3),
        ("utilisation", "Utilisation (%)", 100, 1), ("pof_mean_wait", "Price of fairness (%)", 100, 1)]
    if dataset == "synthetic":
        cols[1:1] = [("true_unresolved_share", "True problems unresolved (%)", 100, 1),
                     ("true_unresolved_share_worst_q", "Worst-quartile unresolved (%)", 100, 1),
                     ("true_unresolved_share_gap", "Unresolved gap (pp)", 100, 1)]
    primary = "true_unresolved_share_worst_q" if dataset == "synthetic" else "sla_fail_share_worst_q"
    rows = []
    order = s.drop_duplicates("policy_key").assign(_l=lambda d: d["letter"].fillna("").replace("", "Z"))
    for key in order.sort_values(["_l", "family", "epsilon"], na_position="first")["policy_key"]:
        g = s[s["policy_key"] == key].set_index("metric")
        row = {"Policy": g["label"].iloc[0]}
        for m, name, scale, digits in cols:
            if m in g.index:
                row[name] = _fmt(g.loc[m, "mean"], g.loc[m, "ci_lo"], g.loc[m, "ci_hi"], scale, digits)
        p = t[(t["policy_key"] == key) & (t["metric"] == primary)]
        row[f"p vs B ({name_of(primary)})"] = f"{p['holm_p'].iloc[0]:.3f}" if len(p) else "—"
        rows.append(row)
    return pd.DataFrame(rows)


def name_of(metric: str) -> str:
    return {"true_unresolved_share_worst_q": "worst-q unresolved, Holm",
            "sla_fail_share_worst_q": "worst-q SLA failures, Holm"}.get(metric, metric)


def to_markdown(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)


def write_tables(res: dict[str, pd.DataFrame], cfg: dict[str, Any], path: str) -> dict[str, pd.DataFrame]:
    tables = {ds: main_table(res["summary"], res["paired_tests"], cfg, ds) for ds in ("real", "synthetic")
              if (res["summary"]["dataset"] == ds).any()}
    parts = ["# Generated result tables", "",
             "Means over replication units with 95% percentile-bootstrap CIs; p = Holm-adjusted two-sided "
             "Wilcoxon signed-rank test, paired by unit, against B (efficiency-only LP).", ""]
    for ds, t in tables.items():
        parts += [f"## {ds.capitalize()} data", "", to_markdown(t), ""]
    tests = res["paired_tests"]
    main = tests[tests["study"] == "main"]
    keep = ["dataset", "policy_key", "metric", "n", "baseline_mean", "policy_mean", "diff_mean", "diff_ci_lo",
            "diff_ci_hi", "wins", "losses", "wilcoxon_p", "holm_p"]
    parts += ["## Paired tests vs B (main study)", "", to_markdown(main[keep].round(4)), ""]
    sens = res["summary"][res["summary"]["metric"].isin(["mean_wait_h", "sla_fail_share_worst_q",
                                                          "true_unresolved_share_worst_q"])
                          & res["summary"]["study"].isin(["main", "sensitivity"])]
    sens = sens[sens["family"].isin(SENS_FAMILIES)]
    sens = sens[(sens["epsilon"].isna()) | (sens["epsilon"] == cfg["experiments"]["sensitivity"]["epsilon"])]
    piv = sens.pivot_table(index=["dataset", "metric", "inspectors", "cycle_hours"], columns="label",
                           values="mean").round(3).reset_index()
    parts += ["## Sensitivity (means)", "", to_markdown(piv), ""]
    rob = robustness_table(res)
    if not rob.empty:
        parts += ["## Robustness (semi-synthetic; difference vs B on the same seeds, mean [95% CI], Holm p)", "",
                  to_markdown(rob), ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return tables


ROBUST_METRICS = [("true_unresolved_share_worst_q", "Worst-q unresolved"),
                  ("true_unresolved_share_gap", "Unresolved gap"), ("true_unresolved_share", "All unresolved"),
                  ("sla_fail_share_worst_q", "Worst-q SLA failures")]


def robustness_table(res: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per robustness variant and policy: paired difference vs B (pp) and Holm p."""
    t = res["paired_tests"]
    t = t[t["study"] == "robustness"]
    if t.empty:
        return pd.DataFrame()
    labels = res["runs"].drop_duplicates("policy_key").set_index("policy_key")["label"]
    rows = []
    for (variant, key), g in t.groupby(["variant", "policy_key"], sort=False):
        g = g.set_index("metric")
        row: dict[str, Any] = {"Variant": variant, "Policy": labels.get(key, key)}
        for m, name in ROBUST_METRICS:
            if m in g.index:
                r = g.loc[m]
                row[f"{name} (pp)"] = (f"{r['diff_mean'] * 100:+.1f} [{r['diff_ci_lo'] * 100:+.1f}, "
                                       f"{r['diff_ci_hi'] * 100:+.1f}] p={r['holm_p']:.3f}")
        rows.append(row)
    return pd.DataFrame(rows)


def headline(res: dict[str, pd.DataFrame], cfg: dict[str, Any], n_tasks: int, runtime_s: float) -> dict[str, Any]:
    s = res["summary"]
    s = s[(s["study"] == "main") & (s["variant"] == "default")]
    e = cfg["experiments"]["highlight_epsilon"]

    def get(ds: str, key: str, metric: str) -> dict[str, float] | None:
        r = s[(s["dataset"] == ds) & (s["policy_key"] == key) & (s["metric"] == metric)]
        return None if r.empty else {k: float(r[k].iloc[0]) for k in ("mean", "ci_lo", "ci_hi")}

    keys = {"A": "fcfs-raw", "B": "efficiency_lp-raw", "C": f"fair_lp-raw-e{e:g}",
            "D": f"fair_lp-corrected-e{e:g}", "E": "efficiency_lp-corrected"}
    metrics = ["mean_wait_h", "sla_fail_share", "sla_fail_share_worst_q", "sla_fail_share_gap", "gini_nta_wait",
               "pof_mean_wait", "true_unresolved_share", "true_unresolved_share_worst_q",
               "true_unresolved_share_gap"]
    head = {ds: {letter: {m: get(ds, k, m) for m in metrics if get(ds, k, m)} for letter, k in keys.items()}
            for ds in ("real", "synthetic")}
    units = res["runs"][res["runs"]["study"] == "main"].groupby("dataset")["unit"].nunique().to_dict()
    return {"generated_utc": datetime.now(UTC).isoformat(timespec="seconds"), "highlight_epsilon": e,
            "units": units, "tasks": n_tasks, "runtime_s": round(runtime_s, 1),
            "sla_hours": cfg["experiments"]["sla_hours"], "setting": asdict(default_setting(cfg)),
            "policies": keys, "headline": head}


# --------------------------------------------------------------------------- main
def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # labels contain ε; Windows consoles default to cp1252
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("estimate.underreporting").setLevel(logging.ERROR)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["inprocess", "kafka"], default="inprocess")
    ap.add_argument("--only", nargs="+", choices=["main", "sensitivity", "robustness"],
                    default=["main", "sensitivity", "robustness"])
    ap.add_argument("--quick", action="store_true", help="2 windows / 2 seeds: smoke test")
    ap.add_argument("--workers", type=int, help="parallel processes (default from config)")
    ap.add_argument("--plot-only", action="store_true", help="redraw figures and tables from saved CSVs")
    args = ap.parse_args()
    cfg = load_config()
    out = data_path("results")
    t0 = time.time()

    if args.plot_only:
        runs = pd.read_csv(out / "runs.csv")
        quarts = pd.read_csv(out / "quartiles.csv")
        nmap = pd.read_csv(out / "nta_map.csv")
        series = pd.read_csv(out / "demo_failure_series.csv")
        n_tasks = len(runs)
        previous = out / "summary.json"  # keep the runtime of the run that produced runs.csv
        if previous.exists():
            t0 -= json.loads(previous.read_text(encoding="utf-8")).get("runtime_s", 0.0)
    else:
        tasks = build_tasks(cfg, args.only, args.quick)
        workers = args.workers or cfg["experiments"]["workers"] or max(1, (os.cpu_count() or 2) - 2)
        log.info("%d tasks on %d workers (%s backend)", len(tasks), workers, args.backend)
        runs, quarts, ntas = run_all(tasks, args.backend, workers)
        nmap = nta_map(ntas)
        series = demo_series(cfg)
        n_tasks = len(tasks)
        runs.to_csv(out / "runs.csv", index=False)
        quarts.to_csv(out / "quartiles.csv", index=False)
        nmap.to_csv(out / "nta_map.csv", index=False)
        series.to_csv(out / "demo_failure_series.csv", index=False)

    res = analyse(runs, quarts, cfg)
    for name in ("summary", "quartile_summary", "paired_tests"):
        res[name].to_csv(out / f"{name}.csv", index=False)
    sens = res["summary"][res["summary"]["family"].isin(SENS_FAMILIES)
                          & res["summary"]["study"].isin(["main", "sensitivity"])]
    sens.to_csv(out / "sensitivity_summary.csv", index=False)
    rob = robustness_table(res)
    if not rob.empty:
        rob.to_csv(out / "robustness_table.csv", index=False)
    tables = write_tables(res, cfg, str(out / "tables.md"))
    for ds, t in tables.items():
        t.to_csv(out / f"main_table_{ds}.csv", index=False)
    summary = headline(res, cfg, n_tasks, time.time() - t0)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    from evaluate import figures  # matplotlib import is slow; keep it out of worker processes
    figures.draw_all(res, quarts, nmap, series, cfg)
    for ds, t in tables.items():
        print(f"\n== {ds}\n{t.to_string(index=False)}")
    log.info("done in %.0fs; results in %s", time.time() - t0, out)


if __name__ == "__main__":
    main()
