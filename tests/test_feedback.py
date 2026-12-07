"""Verification of the feedback-loop update rule and of the robustness variants."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from common.config import load_config
from evaluate.feedback import update_reporting
from evaluate.run_experiments import build_tasks, variant_config


def test_reporting_falls_with_poor_service_and_rises_with_good_service() -> None:
    p = {"A": 0.5, "B": 0.5, "C": 0.5}
    fail = pd.Series({"A": 0.6, "B": 0.0, "D": 1.0})  # C has no reports, D is unknown
    out = update_reporting(p, fail, beta=2.0, tolerance=0.1, p_min=0.05, p_max=0.95)
    assert out["A"] == pytest.approx(1 / (1 + np.exp(1.0)))   # logit 0 - 2 * 0.5
    assert out["B"] == pytest.approx(1 / (1 + np.exp(-0.2)))  # logit 0 + 2 * 0.1
    assert out["C"] == 0.5 and "D" not in out
    assert update_reporting({"A": 0.06}, pd.Series({"A": 1.0}), 5.0, 0.0, 0.05, 0.95)["A"] == 0.05


def test_variant_config_changes_only_its_parameter() -> None:
    cfg = load_config()
    g = variant_config(cfg, "gradient:reversed")
    assert g["synthetic"]["report_prob_by_quartile"] == cfg["experiments"]["robustness"]["gradients"]["reversed"]
    assert cfg["synthetic"]["report_prob_by_quartile"] != g["synthetic"]["report_prob_by_quartile"]  # copy
    assert variant_config(cfg, "hit:0.25")["dispatch"]["proactive_hit_rate"] == 0.25
    assert variant_config(cfg, "scenario:hurdle")["synthetic"]["scenario_for_dispatch"] == "hurdle"
    assert variant_config(cfg, "default") is cfg
    with pytest.raises(ValueError):
        variant_config(cfg, "nonsense:1")


def test_robustness_tasks_pair_every_policy_with_baseline_per_variant() -> None:
    tasks = build_tasks(load_config(), ["robustness"], quick=True)
    by_variant: dict[str, set[str]] = {}
    for t in tasks:
        by_variant.setdefault(t.variant, set()).add(t.spec.key)
    assert "gradient:reversed" in by_variant and "scenario:hurdle" in by_variant
    assert all("efficiency_lp-raw" in keys and "efficiency_lp-corrected" in keys for keys in by_variant.values())


def test_building_size_check_removes_a_pure_size_gradient() -> None:
    # same per-tenant calling in both quartiles, but Q1 has big buildings that get more repeat calls
    from estimate.building_size import check

    rng = np.random.default_rng(0)
    rows = []
    for q, units, mu in ((1, 80.0, 2.0), (1, 3.0, 0.5), (4, 3.0, 0.5)):
        n = rng.poisson(mu, 4000)
        rows += [{"income_quartile": q, "unitsres": units, "n": int(k)} for k in n if k > 0]
    res = check(pd.DataFrame(rows), [1.0, 6.0, 50.0, np.inf], kmax=30, min_mu=0.05).set_index("income_quartile")
    assert res.loc[1, "p_raw"] > res.loc[4, "p_raw"] + 0.1     # pooled: Q1 looks like a better reporter
    assert res.loc[1, "p_band_1-5"] == pytest.approx(res.loc[4, "p_band_1-5"], abs=0.05)  # same within band
