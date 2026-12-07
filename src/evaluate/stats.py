"""Statistics over replicated runs: bootstrap confidence intervals and paired tests.

The unit of replication is one replayed period (a fixed real-data window, or one semi-synthetic
seed). Every policy is replayed on the same units, so comparisons are *paired* by unit.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from scipy import stats as sps


def bootstrap_ci(values: Sequence[float] | np.ndarray, n_resamples: int, level: float,
                 rng: np.random.Generator) -> tuple[float, float]:
    """Percentile bootstrap CI of the mean."""
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan
    if len(x) == 1 or np.all(x == x[0]):
        return float(x[0]), float(x[0])
    means = rng.choice(x, size=(n_resamples, len(x)), replace=True).mean(axis=1)
    a = (1 - level) / 2
    return float(np.quantile(means, a)), float(np.quantile(means, 1 - a))


def wilcoxon_p(diffs: Sequence[float] | np.ndarray) -> float:
    """Two-sided Wilcoxon signed-rank p-value of paired differences (1.0 if all are zero)."""
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    if len(d) == 0 or np.allclose(d, 0):
        return 1.0
    return float(sps.wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)


def holm(pvalues: Sequence[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values (same order as the input)."""
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj.tolist()


def summarise(df: pd.DataFrame, by: list[str], metrics: list[str], n_resamples: int, level: float,
              seed: int) -> pd.DataFrame:
    """Long table: one row per group x metric with mean, bootstrap CI, sd and n."""
    rng = np.random.default_rng(seed)
    rows = []
    for key, g in df.groupby(by, sort=False, dropna=False):
        key = key if isinstance(key, tuple) else (key,)
        for m in metrics:
            if m not in g or g[m].isna().all():
                continue
            x = g[m].to_numpy(dtype=float)
            lo, hi = bootstrap_ci(x, n_resamples, level, rng)
            rows.append({**dict(zip(by, key, strict=True)), "metric": m, "mean": float(np.nanmean(x)),
                         "ci_lo": lo, "ci_hi": hi, "sd": float(np.nanstd(x, ddof=1)) if len(x) > 1 else 0.0,
                         "n": int(np.isfinite(x).sum())})
    return pd.DataFrame(rows)


def paired_vs_baseline(df: pd.DataFrame, unit: str, policy: str, baseline: str, metrics: list[str],
                       n_resamples: int, level: float, seed: int) -> pd.DataFrame:
    """Each policy vs ``baseline`` on the same units: mean difference, its CI, Wilcoxon p, Holm p.

    Holm's correction is applied per metric across all policies compared with the baseline.
    """
    rng = np.random.default_rng(seed)
    base = df[df[policy] == baseline].set_index(unit)
    if base.empty:
        raise ValueError(f"baseline {baseline!r} not found in column {policy!r}")
    rows = []
    for pol, g in df[df[policy] != baseline].groupby(policy, sort=False):
        g = g.set_index(unit)
        common = g.index.intersection(base.index)
        for m in metrics:
            if m not in g or g[m].isna().all():
                continue
            d = (g.loc[common, m] - base.loc[common, m]).to_numpy(dtype=float)
            lo, hi = bootstrap_ci(d, n_resamples, level, rng)
            b = float(base.loc[common, m].mean())
            rows.append({policy: pol, "metric": m, "n": len(common), "baseline_mean": b,
                         "policy_mean": float(g.loc[common, m].mean()), "diff_mean": float(np.mean(d)),
                         "diff_ci_lo": lo, "diff_ci_hi": hi,
                         "rel_diff": float(np.mean(d) / b) if b else np.nan,
                         "wins": int((d < 0).sum()), "losses": int((d > 0).sum()),
                         "wilcoxon_p": wilcoxon_p(d)})
    out = pd.DataFrame(rows)
    if not out.empty:
        out["holm_p"] = out.groupby("metric")["wilcoxon_p"].transform(lambda s: holm(s.tolist()))
    return out
