"""Configuration and path helpers shared by all Python modules."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def load_config(path: Path | None = None) -> dict[str, Any]:
    """Load ``config.yaml`` (cached) and the ``.env`` secrets into the environment."""
    load_dotenv(REPO_ROOT / ".env")
    cfg_path = path or REPO_ROOT / "config.yaml"
    with cfg_path.open(encoding="utf-8") as f:
        cfg: dict[str, Any] = yaml.safe_load(f)
    return cfg


def data_path(kind: str, name: str = "") -> Path:
    """Absolute path under one of the configured directories (raw, processed, figures, runs)."""
    base = REPO_ROOT / load_config()["paths"][kind]
    base.mkdir(parents=True, exist_ok=True)
    return base / name if name else base


def secret(name: str, required: bool = True) -> str:
    """Read a secret from the environment (populated from ``.env``); "" if absent and optional."""
    load_config()
    value = os.environ.get(name, "").strip()
    if not value and required:
        raise RuntimeError(f"{name} is not set; add it to .env (see .env.example)")
    return value
