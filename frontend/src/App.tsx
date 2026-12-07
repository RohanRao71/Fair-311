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
type Theme = "light" | "dark";
const BASELINE = "efficiency_lp-raw";
const PAGES: [Page, string, string][] = [["live", "Live replay", "1"], ["compare", "Side-by-side", "2"], ["results", "Results", "3"]];
const SPEEDS = [0.5, 1, 2, 4, 8, 12, 20];

/** useState that survives page reloads (localStorage). */
function usePersistent<T>(key: string, initial: T): [T, (v: T) => void] {
  const [v, setV] = useState<T>(() => {
    try {
      const s = localStorage.getItem(`fair311.${key}`);
      if (!s) return initial;
      const saved = JSON.parse(s) as T;
      // objects: merge so settings added later still get their defaults
      return typeof initial === "object" && initial !== null ? { ...initial, ...saved } : saved;
    } catch {
      return initial;
    }
  });
  const set = (x: T) => {
    setV(x);
    try { localStorage.setItem(`fair311.${key}`, JSON.stringify(x)); } catch { /* private mode */ }
  };
  return [v, set];
}

const Logo = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
    <path d="M3 10.5 12 3l9 7.5" /><path d="M5 9.5V21h14V9.5" /><path d="M12 12.5c-1.4 1.5-2 2.6-2 3.6a2 2 0 0 0 4 0c0-1-.6-2.1-2-3.6z" />
  </svg>
);

export default function App() {
  const [page, setPage] = usePersistent<Page>("page", "live");
  const [theme, setTheme] = usePersistent<Theme>("theme",
    window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  const [options, setOptions] = useState<Options | null>(null);
  const [status, setStatus] = useState<Status | null>(null);
  const [geo, setGeo] = useState<GeoJSON.FeatureCollection | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [help, setHelp] = useState(false);
  const [ctl, setCtl] = usePersistent<ControlState>("controls", {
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

  useEffect(() => { document.documentElement.dataset.theme = theme; }, [theme]);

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
  const running = !!session && ["running", "warming_up", "starting"].includes(session.status);
  const toggleFullscreen = () => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else void document.documentElement.requestFullscreen?.();
  };
  const changeSpeed = (dir: 1 | -1) => {
    const i = SPEEDS.findIndex((s) => s >= ctl.speed);
    const next = SPEEDS[Math.min(SPEEDS.length - 1, Math.max(0, (i < 0 ? SPEEDS.length - 1 : i) + dir))];
    setCtl({ ...ctl, speed: next });
    if (session) void run(() => api.speed(next));
  };

  // keyboard shortcuts (ignored while typing in a form control)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (e.ctrlKey || e.metaKey || e.altKey || tag === "SELECT" || tag === "TEXTAREA" || (tag === "INPUT" && e.key !== " ")) return;
      const k = e.key.toLowerCase();
      if (k === " " && page !== "results") {
        e.preventDefault();
        if (session?.status === "paused") void run(() => api.control("resume"));
        else if (running) void run(() => api.control("pause"));
        else void start();
      } else if (k === "r" && session) void run(() => api.control("reset"));
      else if (k === "1" || k === "2" || k === "3") setPage(PAGES[Number(k) - 1][0]);
      else if (k === "+" || k === "=") changeSpeed(1);
      else if (k === "-" || k === "_") changeSpeed(-1);
      else if (k === "d") setTheme(theme === "dark" ? "light" : "dark");
      else if (k === "f") toggleFullscreen();
      else if (k === "?" || k === "h") setHelp(!help);
      else if (k === "escape") setHelp(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const sides = session?.sides ?? [];
  const leftKey = sides[0];
  const rightKey = sides[1];
  const left = leftKey ? frames[leftKey] ?? [] : [];
  const right = rightKey ? frames[rightKey] ?? [] : [];
  const label = (k?: string) => options?.policies.find((p) => p.key === k)?.label ?? k ?? "";
  const progress = session?.total_cycles ? Math.min(1, session.cycles_done / session.total_cycles) : 0;
  const now = left.at(-1);

  // browser tab title shows the replay state (handy when presenting from another window)
  useEffect(() => {
    const icon = !session ? "" : session.status === "paused" ? "⏸ " : running ? "▶ " : session.status === "finished" ? "✓ " : "";
    document.title = `${icon}${session ? `${Math.round(progress * 100)}% · ` : ""}fair-311 · Fair inspector dispatch`;
  }, [session, running, progress]);

  const modeBadge = useMemo(() => {
    if (session) return session.mode === "kafka" ? "LIVE · Kafka" : "OFFLINE playback";
    if (!status) return "backend unreachable";
    return status.kafka_available ? "Kafka available" : "Offline mode";
  }, [session, status]);

  return (
    <div className="app">
      <div className="hero">
        <header className="hero-top">
          <div className="brand">
            <div className="logo"><Logo /></div>
            <div>
              <h1>Bias-aware fair dispatch of housing inspectors</h1>
              <div className="subtitle">NYC 311 heat / hot-water complaints · replay of {options?.demo.days ?? 7} days from {options?.demo.start ?? "…"} · 4-hour dispatch cycles</div>
            </div>
          </div>
          <div className="header-right">
            <span className={`badge ${session?.mode === "kafka" ? "live" : ""}`} title={connected ? "stream connected" : "stream disconnected"}>
              <span className={`dot ${connected ? "on" : ""}`} />{modeBadge}
            </span>
            <button className="icon-btn" title="Toggle dark mode (D)" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
              {theme === "dark" ? "☀" : "☾"}
            </button>
            <button className="icon-btn" title="Fullscreen (F)" onClick={toggleFullscreen}>⛶</button>
            <button className="icon-btn" title="Keyboard shortcuts (?)" onClick={() => setHelp(true)}>?</button>
          </div>
        </header>
        <nav className="tabs">
          {PAGES.map(([p, t, key]) => (
            <button key={p} className={p === page ? "active" : ""} onClick={() => setPage(p)}>{t} <kbd>{key}</kbd></button>
          ))}
        </nav>
      </div>

      <main>
        {error && <div className="panel error">{error}</div>}

        {page !== "results" && (
          <>
            <Controls options={options} value={ctl} onChange={setCtl} session={session} sideBySide={page === "compare"}
              kafka={!!status?.kafka_available} onStart={start}
              onPause={() => run(() => api.control("pause"))} onResume={() => run(() => api.control("resume"))}
              onReset={() => run(() => api.control("reset"))} onSpeed={(s) => run(() => api.speed(s))} />
            <div className="statusbar">
              <span className={`pill ${session?.status ?? ""}`}>
                {session ? session.status.replace("_", " ") : "idle"}
              </span>
              {session?.status === "warming_up" && <span>replaying the week before the demo…</span>}
              <span className="progress"><span style={{ width: `${progress * 100}%` }} /></span>
              <span className="clock">{now ? now.time : "–"}</span>
              <span>cycle {session?.cycles_done ?? 0}/{session?.total_cycles ?? "–"}</span>
              {session?.error && <span className="error-text">{session.error}</span>}
            </div>
          </>
        )}

        {page === "live" && (
          <div className="grid-live">
            <div>
              <div className="side-title">{label(leftKey) || "No replay running: press Start or Space"}</div>
              <MapView geo={geo} frame={now} height={580} />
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
                <div className={`side-title ${i === 0 ? "baseline" : ""}`}>
                  {k ? label(k) : i === 0 ? label(BASELINE) : "Choose a policy and press Start"}
                </div>
                <MapView geo={geo} frame={f.at(-1)} height={420} />
                <FairnessPanel frame={f.at(-1)} compact />
                <DecisionLog frames={f} max={8} />
              </div>
            ))}
          </div>
        )}

        {page === "results" && <ResultsPage />}
      </main>

      <footer>
        <span>
          Efficiency-only (B) stands in for current practice; real HPD dispatch decisions are not public.
          Coverage = inspections ÷ open incidents in the cycle; gap = best − worst income quartile.
        </span>
        <span>Press <kbd>?</kbd> for keyboard shortcuts</span>
      </footer>

      {help && (
        <div className="help" onClick={() => setHelp(false)}>
          <div className="help-card" onClick={(e) => e.stopPropagation()}>
            <h3>Keyboard shortcuts</h3>
            <table><tbody>
              {[["Space", "Start / pause / resume"], ["R", "Reset the replay"], ["1 · 2 · 3", "Live · Side-by-side · Results"],
                ["+ / −", "Faster / slower"], ["D", "Dark / light mode"], ["F", "Fullscreen (presenting)"],
                ["← / →", "Previous / next figure (zoomed)"], ["Esc", "Close"]].map(([k, t]) => (
                <tr key={k}><td><kbd>{k}</kbd></td><td>{t}</td></tr>
              ))}
            </tbody></table>
            <div className="muted small-note">Your settings (tab, policy, ε, speed, theme) are remembered.</div>
          </div>
        </div>
      )}
    </div>
  );
}
