import { useEffect, useMemo, useState } from "react";
import type { Options, Status } from "./api";
import { api, useSession } from "./api";
import { Controls, policyKey } from "./components/Controls";
import type { ControlState } from "./components/Controls";
import { DecisionLog } from "./components/DecisionLog";
import { FairnessPanel } from "./components/FairnessPanel";
import { MapView } from "./components/MapView";
import { ResultsPage } from "./components/ResultsPage";

type Page = "live" | "compare" | "results";
const BASELINE = "efficiency_lp-raw";

export default function App() {
  const [page, setPage] = useState<Page>("live");
  const [options, setOptions] = useState<Options | null>(null);
  const [status, setStatus] = useState<Status | null>(null);
  const [geo, setGeo] = useState<GeoJSON.FeatureCollection | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ctl, setCtl] = useState<ControlState>({
    mode: "auto", dataset: "synthetic", family: "fair_lp-corrected", eps: 0.1, speed: 2,
  });
  const { status: session, frames, connected } = useSession();

  useEffect(() => {
    api.options().then(setOptions).catch((e) => setError(String(e)));
    api.geo().then(setGeo).catch((e) => setError(String(e)));
    const poll = () => api.status().then(setStatus).catch(() => setStatus(null));
    poll();
    const t = window.setInterval(poll, 5000);
    return () => window.clearInterval(t);
  }, []);

  const run = async (f: () => Promise<unknown>) => {
    setError(null);
    try {
      await f();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  };

  const start = () => run(() => {
    const key = policyKey(ctl.family, ctl.eps);
    const compare = page === "compare";
    return api.start({
      mode: ctl.mode, dataset: ctl.dataset, speed: ctl.speed,
      left: compare ? BASELINE : key, right: compare ? (key === BASELINE ? null : key) : null,
    });
  });

  const sides = session?.sides ?? [];
  const leftKey = sides[0];
  const rightKey = sides[1];
  const left = leftKey ? frames[leftKey] ?? [] : [];
  const right = rightKey ? frames[rightKey] ?? [] : [];
  const label = (k?: string) => options?.policies.find((p) => p.key === k)?.label ?? k ?? "";
  const progress = session?.total_cycles ? Math.min(1, session.cycles_done / session.total_cycles) : 0;
  const now = left.at(-1);

  const modeBadge = useMemo(() => {
    if (session) return session.mode === "kafka" ? "LIVE · Kafka" : "OFFLINE playback";
    if (!status) return "backend unreachable";
    return status.kafka_available ? "Kafka available" : "offline mode";
  }, [session, status]);

  return (
    <div className="app">
      <header>
        <div>
          <h1>Bias-aware fair dispatch of housing inspectors</h1>
          <div className="subtitle">NYC 311 heat / hot-water complaints · replay of {options?.demo.days ?? 7} days from {options?.demo.start ?? "…"} · 4-hour dispatch cycles</div>
        </div>
        <div className="header-right">
          <span className={`badge ${session?.mode === "kafka" ? "live" : ""}`}>{modeBadge}</span>
          <span className={`dot ${connected ? "on" : ""}`} title={connected ? "stream connected" : "stream disconnected"} />
        </div>
      </header>
      <nav className="tabs">
        {([["live", "Live replay"], ["compare", "Side-by-side"], ["results", "Results"]] as [Page, string][]).map(([p, t]) => (
          <button key={p} className={p === page ? "active" : ""} onClick={() => setPage(p)}>{t}</button>
        ))}
      </nav>
      {error && <div className="panel error">{error}</div>}

      {page !== "results" && (
        <>
          <Controls options={options} value={ctl} onChange={setCtl} session={session} sideBySide={page === "compare"}
            kafka={!!status?.kafka_available} onStart={start}
            onPause={() => run(() => api.control("pause"))} onResume={() => run(() => api.control("resume"))}
            onReset={() => run(() => api.control("reset"))} onSpeed={(s) => run(() => api.speed(s))} />
          <div className="statusbar">
            <span>{session ? `${session.status.replace("_", " ")}${session.status === "warming_up" ? " (replaying the week before the demo)" : ""}` : "idle"}</span>
            <span className="progress"><span style={{ width: `${progress * 100}%` }} /></span>
            <span>{now ? now.time : "–"} · cycle {session?.cycles_done ?? 0}/{session?.total_cycles ?? "–"}</span>
            {session?.error && <span className="error-text">{session.error}</span>}
          </div>
        </>
      )}

      {page === "live" && (
        <div className="grid-live">
          <div>
            <div className="side-title">{label(leftKey) || "No replay running"}</div>
            <MapView geo={geo} frame={now} height={560} />
          </div>
          <div className="stack">
            <FairnessPanel frame={now} />
            <DecisionLog frames={left} />
          </div>
        </div>
      )}

      {page === "compare" && (
        <div className="grid-compare">
          {[{ k: leftKey, f: left }, { k: rightKey, f: right }].map(({ k, f }, i) => (
            <div key={i} className="stack">
              <div className="side-title">{k ? label(k) : i === 0 ? label(BASELINE) : "Choose a policy and press Start"}</div>
              <MapView geo={geo} frame={f.at(-1)} height={420} />
              <FairnessPanel frame={f.at(-1)} compact />
              <DecisionLog frames={f} max={8} />
            </div>
          ))}
        </div>
      )}

      {page === "results" && <ResultsPage />}
      <footer>
        Efficiency-only (B) stands in for current practice; real HPD dispatch decisions are not public.
        Coverage = inspections ÷ open incidents in the cycle; gap = best − worst income quartile.
      </footer>
    </div>
  );
}
