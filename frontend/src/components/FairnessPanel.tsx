import type { Frame, QuartileRow } from "../api";
import { fmt } from "../api";

// Ordinal blue ramp shared with the matplotlib figures (src/common/plotting.py): Q1 light -> Q4 dark.
export const QUARTILE_COLORS: Record<number, string> = { 1: "#84b9f3", 2: "#338ced", 3: "#1b64be", 4: "#0e3d7e" };
const Q_LABEL: Record<number, string> = { 1: "Q1 lowest income", 2: "Q2", 3: "Q3", 4: "Q4 highest income" };

interface Metric {
  title: string;
  hint: string;
  value: (r: QuartileRow) => number | null;
  format: (v: number | null) => string;
}

const METRICS: Metric[] = [
  {
    title: "Backlog served this cycle",
    hint: "inspections ÷ open incidents (higher is better)",
    value: (r) => r.coverage,
    format: (v) => fmt.pct(v),
  },
  {
    title: "Mean wait of served incidents so far",
    hint: "hours from first report to inspection (lower is better)",
    value: (r) => r.cum_mean_wait_h,
    format: (v) => fmt.h(v),
  },
  {
    title: "Served after the SLA so far",
    hint: "share of inspections that came too late (lower is better)",
    value: (r) => r.cum_late_share,
    format: (v) => fmt.pct(v),
  },
];

function Bars({ rows, metric }: { rows: QuartileRow[]; metric: Metric }) {
  const vals = rows.map((r) => metric.value(r));
  const max = Math.max(1e-9, ...vals.map((v) => v ?? 0));
  return (
    <div className="metric">
      <div className="metric-title">{metric.title}</div>
      <div className="metric-hint">{metric.hint}</div>
      {rows.map((r, i) => (
        <div className="bar-row" key={r.q}>
          <span className="bar-label">{Q_LABEL[r.q]}</span>
          <span className="bar-track">
            <span className="bar" style={{ width: `${((vals[i] ?? 0) / max) * 100}%`, background: QUARTILE_COLORS[r.q] }} />
          </span>
          <span className="bar-value">{metric.format(vals[i])}</span>
        </div>
      ))}
    </div>
  );
}

export function FairnessPanel({ frame, compact = false }: { frame: Frame | undefined; compact?: boolean }) {
  if (!frame) return <div className="panel muted">Start a replay to see per-quartile service.</div>;
  const gap = frame.coverage_gap;
  const base = frame.baseline_coverage_gap;
  const open = frame.quartiles.reduce((s, r) => s + r.open, 0);
  const late = frame.quartiles.reduce((s, r) => s + r.over_sla, 0);
  return (
    <div className="panel">
      <div className="kpis">
        <div className="kpi">
          <div className="kpi-value">{fmt.num(gap)}</div>
          <div className="kpi-label">coverage gap (best − worst quartile)</div>
          {base != null && (
            <div className="kpi-sub">efficiency-only would be {fmt.num(base)}</div>
          )}
        </div>
        <div className="kpi">
          <div className="kpi-value">{open.toLocaleString()}</div>
          <div className="kpi-label">open incidents</div>
          <div className="kpi-sub">{late.toLocaleString()} already past the SLA</div>
        </div>
      </div>
      {(compact ? METRICS.slice(0, 2) : METRICS).map((m) => (
        <Bars key={m.title} rows={frame.quartiles} metric={m} />
      ))}
    </div>
  );
}
