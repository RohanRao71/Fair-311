"""FastAPI backend of the demo dashboard.

    uv run python -m dashboard.app [--offline] [--port 8000] [--host 127.0.0.1]

Then open http://localhost:8000 (the built React app in ``frontend/dist``), or run the Vite dev
server (``npm run dev`` in ``frontend/``), which proxies ``/api`` and ``/ws`` here.

Modes: ``kafka`` (live: real Java topology through Kafka; needs Docker + ``make java-dist``) and
``offline`` (plays the precomputed ``results/demo`` traces). ``auto`` uses Kafka when a broker is
reachable and falls back to offline otherwise; ``--offline`` forces offline for the whole server.

Endpoints: ``GET /api/status``, ``GET /api/options``, ``GET /api/geo``, ``POST /api/session``,
``POST /api/session/{pause|resume|reset}``, ``POST /api/session/speed``, ``WS /ws`` (frames),
``GET /api/results``, ``GET /figures/<name>.png``.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import threading
from pathlib import Path
from typing import Any, Literal

import pandas as pd
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from common.config import REPO_ROOT, data_path
from dashboard.engines import Engine, KafkaEngine, OfflineEngine, SessionState, kafka_available

log = logging.getLogger(__name__)


class StartRequest(BaseModel):
    mode: Literal["auto", "kafka", "offline"] = "auto"
    dataset: Literal["real", "synthetic"] = "real"
    left: str = "fair_lp-corrected-e0.1"
    right: str | None = None
    speed: float = Field(2.0, gt=0, le=50)


class SpeedRequest(BaseModel):
    speed: float = Field(gt=0, le=50)


class Hub:
    """The single replay session of the server (a demo dashboard has one presenter)."""

    def __init__(self, demo_dir: Path, force_offline: bool) -> None:
        self.demo_dir = demo_dir
        self.force_offline = force_offline
        self.engine: Engine | None = None
        self.lock = threading.Lock()

    def index(self) -> dict[str, Any]:
        path = self.demo_dir / "index.json"
        if not path.exists():
            raise HTTPException(503, "offline traces missing: run `uv run python -m dashboard.traces`")
        return json.loads(path.read_text(encoding="utf-8"))

    def kafka_ok(self) -> bool:
        return not self.force_offline and kafka_available()

    def start(self, req: StartRequest) -> SessionState:
        keys = {p["key"] for p in self.index()["policies"]}
        for k in filter(None, (req.left, req.right)):
            if k not in keys:
                raise HTTPException(422, f"unknown policy {k!r}")
        mode = req.mode
        if mode == "kafka" and not self.kafka_ok():
            raise HTTPException(409, "Kafka is not reachable (is Docker running? `docker compose up -d kafka`)")
        if mode == "auto":
            mode = "kafka" if self.kafka_ok() else "offline"
        sides = [req.left] + ([req.right] if req.right and req.right != req.left else [])
        state = SessionState(mode, req.dataset, sides, req.speed)
        with self.lock:
            if self.engine:
                self.engine.stop()
            self.engine = OfflineEngine(state, self.demo_dir) if mode == "offline" else KafkaEngine(state)
            self.engine.start()
        return state

    def require(self) -> Engine:
        if not self.engine:
            raise HTTPException(409, "no session: POST /api/session first")
        return self.engine


def _read_csv(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return json.loads(pd.read_csv(path).to_json(orient="records"))


def create_app(force_offline: bool = False, demo_dir: Path | None = None) -> FastAPI:
    app = FastAPI(title="fair-311 dashboard", version="1.0")
    hub = Hub(demo_dir or data_path("results", "demo"), force_offline)
    app.state.hub = hub
    results, figures = data_path("results"), data_path("figures")

    @app.get("/api/status")
    def status() -> dict[str, Any]:
        has_offline = (hub.demo_dir / "index.json").exists()
        return {"kafka_available": hub.kafka_ok(), "offline_available": has_offline,
                "force_offline": hub.force_offline,
                "session": hub.engine.state.public() if hub.engine else None}

    @app.get("/api/options")
    def options() -> dict[str, Any]:
        return hub.index()

    @app.get("/api/geo")
    def geo() -> FileResponse:
        path = hub.demo_dir / "nta.geojson"
        if not path.exists():
            raise HTTPException(503, "nta.geojson missing: run `uv run python -m dashboard.traces`")
        return FileResponse(path, media_type="application/geo+json")

    @app.post("/api/session")
    def start(req: StartRequest) -> dict[str, Any]:
        return hub.start(req).public()

    # registered before /{action} so "speed" is not taken for an action
    @app.post("/api/session/speed")
    def speed(req: SpeedRequest) -> dict[str, Any]:
        e = hub.require()
        e.set_speed(req.speed)
        return e.state.public()

    @app.post("/api/session/{action}")
    def control(action: Literal["pause", "resume", "reset"]) -> dict[str, Any]:
        e = hub.require()
        if action == "pause":
            e.pause()
        elif action == "resume":
            e.resume()
        else:
            s = e.state
            return hub.start(StartRequest(mode=s.mode, dataset=s.dataset, left=s.sides[0],  # type: ignore[arg-type]
                                          right=s.sides[1] if len(s.sides) > 1 else None, speed=s.speed)).public()
        return e.state.public()

    @app.websocket("/ws")
    async def frames(ws: WebSocket) -> None:
        """Pushes ``{"type": "frame", "side": key, "index": i, "frame": ...}`` for every new frame
        and ``{"type": "status", ...}`` whenever the session changes."""
        await ws.accept()
        engine: Engine | None = None
        sent: dict[str, int] = {}
        last_status: dict[str, Any] | None = None
        try:
            while True:
                if hub.engine is not engine:  # new session: start from its first frame
                    engine, sent = hub.engine, {}
                if engine is not None:
                    st = engine.state.public()
                    if st != last_status:
                        await ws.send_json({"type": "status", **st})
                        last_status = st
                    for side, fr in list(engine.state.frames.items()):
                        while sent.get(side, 0) < len(fr):
                            i = sent.get(side, 0)
                            await ws.send_json({"type": "frame", "side": side, "index": i, "frame": fr[i]})
                            sent[side] = i + 1
                await asyncio.sleep(0.05)
        except WebSocketDisconnect:
            return

    @app.get("/api/results")
    def results_api() -> JSONResponse:
        summary = results / "summary.json"
        figs = sorted(p.name for p in figures.glob("*.png"))
        return JSONResponse({
            "summary": json.loads(summary.read_text(encoding="utf-8")) if summary.exists() else None,
            "main_table": {ds: _read_csv(results / f"main_table_{ds}.csv") for ds in ("real", "synthetic")},
            "figures": figs,
        })

    app.mount("/figures", StaticFiles(directory=figures), name="figures")
    dist = REPO_ROOT / "frontend" / "dist"
    if dist.exists():
        app.mount("/", StaticFiles(directory=dist, html=True), name="frontend")
    return app


def main() -> None:
    import uvicorn

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true", help="never use Kafka (presentation fallback)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    uvicorn.run(create_app(force_offline=args.offline), host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
