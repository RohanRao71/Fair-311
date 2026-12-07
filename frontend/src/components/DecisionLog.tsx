import type { Frame } from "../api";

/** One line per optimizer decision, newest first. */
export function DecisionLog({ frames, max = 60 }: { frames: Frame[]; max?: number }) {
  const rows = frames.slice(-max).reverse();
  return (
    <div className="panel log">
      <div className="panel-title">Decision log</div>
      {rows.length === 0 && <div className="muted">No decisions yet.</div>}
      <ol>
        {rows.map((f) => {
          const delta = f.coverage_gap != null && f.baseline_coverage_gap != null
            ? f.coverage_gap - f.baseline_coverage_gap : null;
          return (
            <li key={f.cycle_id}>
              <span className="log-time">{f.time}</span>
              {delta != null && (
                <span className={`chip ${delta < -0.005 ? "good" : delta > 0.005 ? "bad" : ""}`}>
                  gap {delta > 0 ? "+" : ""}{delta.toFixed(2)}
                </span>
              )}
              <span className="log-text">{f.decision.replace(/^[^:]+: /, "")}</span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
