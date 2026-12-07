import { useEffect, useState } from "react";
import type { Results } from "../api";
import { api } from "../api";

const FIGURE_TITLES: Record<string, string> = {
  "price_of_fairness.png": "Price of fairness",
  "quartile_failures.png": "Service failures by income quartile",
  "nta_map_before_after.png": "Before / after by neighbourhood",
  "failure_timeseries.png": "Service failures over one replayed week",
  "value_of_correction.png": "Ablation: correction on vs off",
  "sensitivity.png": "Sensitivity: inspectors and cycle length",
};

export function ResultsPage() {
  const [res, setRes] = useState<Results | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [ds, setDs] = useState("synthetic");
  const [zoom, setZoom] = useState<string | null>(null);
  useEffect(() => {
    api.results().then(setRes).catch((e) => setErr(String(e)));
  }, []);
  if (err) return <div className="panel error">{err}</div>;
  if (!res) return <div className="panel muted">Loading results…</div>;

  const table = res.main_table[ds] ?? [];
  const cols = table.length ? Object.keys(table[0]) : [];
  const h = res.summary?.headline;
  const pp = (v?: { mean: number }) => (v ? `${(v.mean * 100).toFixed(1)}%` : "–");
  const figs = res.figures.filter((f) => f in FIGURE_TITLES);

  return (
    <div className="results">
      {h && (
        <div className="cards">
          <div className="card">
            <div className="card-value">{pp(h.synthetic?.B?.true_unresolved_share_worst_q)} → {pp(h.synthetic?.D?.true_unresolved_share_worst_q)}</div>
            <div className="card-label">worst-quartile true problems unresolved, B → D (semi-synthetic, ε={res.summary?.highlight_epsilon})</div>
          </div>
          <div className="card">
            <div className="card-value">{pp(h.synthetic?.B?.true_unresolved_share_gap)} → {pp(h.synthetic?.D?.true_unresolved_share_gap)}</div>
            <div className="card-label">best–worst quartile gap in unresolved true problems, B → D</div>
          </div>
          <div className="card">
            <div className="card-value">{pp(h.real?.B?.sla_fail_share)} → {pp(h.real?.D?.sla_fail_share)}</div>
            <div className="card-label">real complaints waiting past the {res.summary?.sla_hours} h SLA, B → D</div>
          </div>
        </div>
      )}
      <div className="panel">
        <div className="panel-title">
          Main comparison (mean [95% bootstrap CI];
          {" "}{res.summary ? Object.entries(res.summary.units).map(([k, n]) => `${n} ${k} units`).join(", ") : ""})
          <span className="tabs small">
            {["synthetic", "real"].map((d) => (
              <button key={d} className={d === ds ? "active" : ""} onClick={() => setDs(d)}>
                {d === "real" ? "Real data" : "Semi-synthetic"}
              </button>
            ))}
          </span>
        </div>
        <div className="table-wrap">
          <table>
            <thead><tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr></thead>
            <tbody>
              {table.map((r) => (
                <tr key={r.Policy} className={r.Policy.startsWith("B.") ? "baseline" : r.Policy.startsWith("D.") ? "ours" : ""}>
                  {cols.map((c) => <td key={c}>{r[c]}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="muted small-note">
          B (efficiency-only LP) models current practice; we do not compare against HPD's actual decisions, which are not public.
          See results/RESULTS.md for the interpretation of every table and figure.
        </div>
      </div>
      <div className="figures">
        {figs.map((f) => (
          <figure key={f} onClick={() => setZoom(f)}>
            <img src={`/figures/${f}`} alt={FIGURE_TITLES[f]} loading="lazy" />
            <figcaption>{FIGURE_TITLES[f]}</figcaption>
          </figure>
        ))}
      </div>
      {zoom && (
        <div className="lightbox" onClick={() => setZoom(null)}>
          <img src={`/figures/${zoom}`} alt={FIGURE_TITLES[zoom]} />
        </div>
      )}
    </div>
  );
}
