// Types and calls for the FastAPI backend (src/dashboard/app.py).
import { useEffect, useRef, useState } from "react";

export interface PolicyOption {
  key: string;
  label: string;
  letter: string;
  policy: string;
  demand: string;
  epsilon: number | null;
}

export interface Options {
  datasets: Record<string, { frames: number; reports: number }>;
  policies: PolicyOption[];
  epsilons: number[];
  sla_hours: number;
  cycle_hours: number;
  demo: { start: string; days: number; warmup_days: number };
}

export interface QuartileRow {
  q: number;
  open: number;
  over_sla: number;
  reactive: number;
  proactive: number;
  coverage: number | null;
  mean_age_h: number;
  cum_served: number;
  cum_mean_wait_h: number | null;
  cum_late_share: number | null;
  cum_proactive: number;
}

export interface Move {
  nta_code: string;
  quartile: number | null;
  delta: number;
}

/** ntas[code] = [open, oldest_h, over_sla, inspections, open_per_1k_renters] */
export type NtaState = [number, number, number, number, number | null];

export interface Frame {
  cycle_id: number;
  ts_ms: number;
  time: string;
  policy_key: string;
  label: string;
  capacity: number;
  ntas: Record<string, NtaState>;
  quartiles: QuartileRow[];
  coverage_gap: number | null;
  baseline_coverage_gap: number | null;
  decision: string;
  moves: Move[];
}

export interface SessionStatus {
  mode: "kafka" | "offline";
  dataset: string;
  sides: string[];
  speed: number;
  status: "starting" | "warming_up" | "running" | "paused" | "finished" | "error";
  error: string | null;
  total_cycles: number | null;
  cycles_done: number;
}

export interface Status {
  kafka_available: boolean;
  offline_available: boolean;
  force_offline: boolean;
  session: SessionStatus | null;
}

export interface StartRequest {
  mode: "auto" | "kafka" | "offline";
  dataset: string;
  left: string;
  right?: string | null;
  speed: number;
}

async function call<T>(method: string, url: string, body?: unknown): Promise<T> {
  const r = await fetch(url, {
    method,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!r.ok) {
    const detail = await r.json().catch(() => ({ detail: r.statusText }));
    throw new Error(typeof detail.detail === "string" ? detail.detail : JSON.stringify(detail.detail));
  }
  return r.json() as Promise<T>;
}

export const api = {
  status: () => call<Status>("GET", "/api/status"),
  options: () => call<Options>("GET", "/api/options"),
  geo: () => call<GeoJSON.FeatureCollection>("GET", "/api/geo"),
  start: (req: StartRequest) => call<SessionStatus>("POST", "/api/session", req),
  control: (action: "pause" | "resume" | "reset") => call<SessionStatus>("POST", `/api/session/${action}`),
  speed: (speed: number) => call<SessionStatus>("POST", "/api/session/speed", { speed }),
  results: () => call<Results>("GET", "/api/results"),
};

export interface Results {
  summary: {
    generated_utc: string;
    highlight_epsilon: number;
    units: Record<string, number>;
    sla_hours: number;
    headline: Record<string, Record<string, Record<string, { mean: number; ci_lo: number; ci_hi: number }>>>;
  } | null;
  main_table: Record<string, Record<string, string>[]>;
  figures: string[];
}

/** Live session over the frame WebSocket: latest status and all frames per side. */
export function useSession() {
  const [status, setStatus] = useState<SessionStatus | null>(null);
  const [frames, setFrames] = useState<Record<string, Frame[]>>({});
  const [connected, setConnected] = useState(false);
  const sessionKey = useRef<string>("");

  useEffect(() => {
    let ws: WebSocket | null = null;
    let closed = false;
    let retry: number | undefined;
    const connect = () => {
      const proto = location.protocol === "https:" ? "wss" : "ws";
      ws = new WebSocket(`${proto}://${location.host}/ws`);
      ws.onopen = () => setConnected(true);
      ws.onclose = () => {
        setConnected(false);
        if (!closed) retry = window.setTimeout(connect, 1000);
      };
      ws.onmessage = (ev) => {
        const m = JSON.parse(ev.data);
        if (m.type === "status") {
          const { type: _t, ...s } = m;
          const key = `${s.mode}|${s.dataset}|${s.sides.join(",")}`;
          if (key !== sessionKey.current || s.cycles_done === 0) {
            sessionKey.current = key;
            if (s.cycles_done === 0) setFrames({});
          }
          setStatus(s as SessionStatus);
        } else if (m.type === "frame") {
          setFrames((prev) => {
            const list = m.index === 0 ? [] : prev[m.side] ?? [];
            if (list.length !== m.index) return prev; // out of order: wait for the server's resend
            return { ...prev, [m.side]: [...list, m.frame as Frame] };
          });
        }
      };
    };
    connect();
    return () => {
      closed = true;
      window.clearTimeout(retry);
      ws?.close();
    };
  }, []);

  return { status, frames, connected };
}

export const fmt = {
  pct: (v: number | null | undefined, digits = 0) => (v == null ? "–" : `${(v * 100).toFixed(digits)}%`),
  h: (v: number | null | undefined) => (v == null ? "–" : `${v.toFixed(0)} h`),
  num: (v: number | null | undefined, digits = 2) => (v == null ? "–" : v.toFixed(digits)),
};
