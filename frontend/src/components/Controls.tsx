import type { Options, SessionStatus } from "../api";

export type Family = "fcfs-raw" | "efficiency_lp-raw" | "fair_lp-raw" | "fair_lp-corrected" | "efficiency_lp-corrected";

export const FAMILIES: { value: Family; label: string }[] = [
  { value: "fcfs-raw", label: "A. FCFS (no optimisation)" },
  { value: "efficiency_lp-raw", label: "B. Efficiency-only (current practice)" },
  { value: "fair_lp-raw", label: "C. Fair, observed demand" },
  { value: "fair_lp-corrected", label: "D. Fair + under-reporting correction" },
  { value: "efficiency_lp-corrected", label: "E. Correction without fairness (ablation)" },
];

export function policyKey(family: Family, eps: number): string {
  return family.startsWith("fair_lp") ? `${family}-e${eps}` : family;
}

export interface ControlState {
  mode: "auto" | "kafka" | "offline";
  dataset: string;
  family: Family;
  eps: number;
  speed: number;
}

interface Props {
  options: Options | null;
  value: ControlState;
  onChange: (v: ControlState) => void;
  session: SessionStatus | null;
  kafka: boolean;
  sideBySide: boolean;
  onStart: () => void;
  onPause: () => void;
  onResume: () => void;
  onReset: () => void;
  onSpeed: (s: number) => void;
}

export function Controls(p: Props) {
  const v = p.value;
  const eps = p.options?.epsilons ?? [0, 0.1, 0.25, 0.5];
  const fair = v.family.startsWith("fair_lp");
  const running = p.session && ["running", "warming_up", "starting"].includes(p.session.status);
  const set = (patch: Partial<ControlState>) => p.onChange({ ...v, ...patch });
  return (
    <div className="controls">
      <label>
        <span>Data</span>
        <select value={v.dataset} onChange={(e) => set({ dataset: e.target.value })}>
          <option value="real">Real complaints</option>
          <option value="synthetic">Semi-synthetic (truth known)</option>
        </select>
      </label>
      <label>
        <span>{p.sideBySide ? "Compare B (efficiency-only) with" : "Policy"}</span>
        <select value={v.family} onChange={(e) => set({ family: e.target.value as Family })}>
          {FAMILIES.filter((f) => !p.sideBySide || f.value !== "efficiency_lp-raw").map((f) => (
            <option key={f.value} value={f.value}>{f.label}</option>
          ))}
        </select>
      </label>
      <label className={fair ? "" : "disabled"}>
        <span>Fairness slack ε = <b>{fair ? v.eps : "–"}</b></span>
        <input type="range" min={0} max={eps.length - 1} step={1} disabled={!fair}
          value={Math.max(0, eps.indexOf(v.eps))}
          onChange={(e) => set({ eps: eps[Number(e.target.value)] })} />
        <span className="range-ends"><span>strict</span><span>loose</span></span>
      </label>
      <label>
        <span>Speed <b>{v.speed}</b> cycles/s</span>
        <input type="range" min={0.5} max={20} step={0.5} value={v.speed}
          onChange={(e) => {
            const s = Number(e.target.value);
            set({ speed: s });
            if (p.session) p.onSpeed(s);
          }} />
        <span className="range-ends"><span>1 cycle = {p.options?.cycle_hours ?? 4} h</span><span /></span>
      </label>
      <label>
        <span>Source</span>
        <select value={v.mode} onChange={(e) => set({ mode: e.target.value as ControlState["mode"] })}>
          <option value="auto">Auto ({p.kafka ? "Kafka live" : "offline"})</option>
          <option value="kafka" disabled={!p.kafka}>Kafka live{p.kafka ? "" : " (unavailable)"}</option>
          <option value="offline">Offline playback</option>
        </select>
      </label>
      <div className="buttons">
        <button className="primary" onClick={p.onStart}>Start</button>
        {p.session?.status === "paused"
          ? <button onClick={p.onResume}>Resume</button>
          : <button onClick={p.onPause} disabled={!running}>Pause</button>}
        <button onClick={p.onReset} disabled={!p.session}>Reset</button>
      </div>
    </div>
  );
}
