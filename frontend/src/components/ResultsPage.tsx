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
  const figs = res ? res.figures.filter((f) => f in FIGURE_TITLES) : [];
  // lightbox keys: arrows browse figures, Esc closes
  useEffect(() => {
    if (!zoom) return;
    const onKey = (e: KeyboardEvent) => {
      const i = figs.indexOf(zoom);
      if (e.key === "Escape") setZoom(null);
      else if (e.key === "ArrowRight") setZoom(figs[(i + 1) % figs.length]);
      else if (e.key === "ArrowLeft") setZoom(figs[(i - 1 + figs.length) % figs.length]);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });
  if (err) return <div className="panel error">{err}</div>;
  if (!res) return <div className="panel muted">Loading results…</div>;

  const table = res.main_table[ds] ?? [];
  const cols = table.length ? Object.keys(table[0]) : [];
  const h = res.summary?.headline;
  const pp = (v?: { mean: number }) => (v ? `${(v.mean * 100).toFixed(1)}%` : "–");
  const pts = (v?: { mean: number }) => (v ? `${(v.mean * 100).toFixed(1)} pp` : "–");
  const downloadCsv = () => {
    const esc = (x: unknown) => `"${String(x ?? "").replace(/"/g, '""')}"`;
    const csv = [cols.map(esc).join(","), ...table.map((r) => cols.map((c) => esc(r[c])).join(","))].join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = `main_table_${ds}.csv`;
    a.click();
    URL.revokeObjectURL(a.href);
  };
  const arrow = (b: string, d: string) => (
    <><span>{b}</span><span className="arrow">→</span><span className="after">{d}</span></>
  );

  return (
    <div className="results">
      {h && (
        <div className="cards">
          <div className="card">
            <div className="card-value">{arrow(pp(h.synthetic?.B?.true_unresolved_share_worst_q), pp(h.synthetic?.D?.true_unresolved_share_worst_q))}</div>
            <div className="card-label">worst-quartile true problems unresolved, B → D (semi-synthetic, ε={res.summary?.highlight_epsilon})</div>
          </div>
          <div className="card">
            <div className="card-value">{arrow(pts(h.synthetic?.B?.true_unresolved_share_gap), pts(h.synthetic?.D?.true_unresolved_share_gap))}</div>
            <div className="card-label">best–worst quartile gap in unresolved true problems, B → D</div>
          </div>
          <div className="card">
            <div className="card-value">{arrow(pp(h.real?.B?.sla_fail_share), pp(h.real?.D?.sla_fail_share))}</div>
            <div className="card-label">real complaints waiting past the {res.summary?.sla_hours} h SLA, B → D</div>
          </div>
        </div>
      )}
      <div className="panel">
        <div className="panel-title">
          Main comparison (mean [95% bootstrap CI];
          {" "}{res.summary ? Object.entries(res.summary.units).map(([k, n]) => `${n} ${k} units`).join(", ") : ""})
          <span className="seg">
            {["synthetic", "real"].map((d) => (
              <button key={d} className={d === ds ? "active" : ""} onClick={() => setDs(d)}>
                {d === "real" ? "Real data" : "Semi-synthetic"}
              </button>
            ))}
          </span>
          <button className="link-btn" onClick={downloadCsv} title="Download this table as CSV">⬇ CSV</button>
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
          <div className="lightbox-caption">{FIGURE_TITLES[zoom]} · ← → to browse · Esc to close</div>
        </div>
      )}
    </div>
  );
}
