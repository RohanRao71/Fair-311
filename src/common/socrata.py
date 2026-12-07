"""Minimal paginated Socrata (SODA 2.x) client for NYC Open Data."""

from __future__ import annotations

import logging
import time
from collections.abc import Iterator
from typing import Any

import requests

from common.config import load_config, secret

log = logging.getLogger(__name__)


class SocrataClient:
    def __init__(self) -> None:
        cfg = load_config()["socrata"]
        self.domain: str = cfg["domain"]
        self.page_size: int = cfg["page_size"]
        self.timeout: int = cfg["timeout_s"]
        self.max_retries: int = cfg["max_retries"]
        self.session = requests.Session()
        token = secret("SOCRATA_APP_TOKEN", required=False)
        if token:  # optional: without it Socrata throttles more but still answers
            self.session.headers["X-App-Token"] = token

    def _get(self, url: str, params: dict[str, Any]) -> requests.Response:
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self.session.get(url, params=params, timeout=self.timeout)
                if resp.status_code in (429, 500, 502, 503, 504):
                    raise requests.HTTPError(f"HTTP {resp.status_code}", response=resp)
                resp.raise_for_status()
                return resp
            except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
                if attempt == self.max_retries:
                    raise
                wait = min(2**attempt, 60)
                log.warning("request failed (%s); retry %d in %ds", exc, attempt, wait)
                time.sleep(wait)
        raise AssertionError("unreachable")

    def iter_rows(
        self,
        dataset: str,
        *,
        select: list[str] | None = None,
        where: str | None = None,
        order: str = ":id",
    ) -> Iterator[list[dict[str, Any]]]:
        """Yield pages of JSON rows. ``order`` must be a stable total order for paging."""
        url = f"https://{self.domain}/resource/{dataset}.json"
        offset = 0
        while True:
            params: dict[str, Any] = {"$limit": self.page_size, "$offset": offset, "$order": order}
            if select:
                params["$select"] = ",".join(select)
            if where:
                params["$where"] = where
            page: list[dict[str, Any]] = self._get(url, params).json()
            if not page:
                return
            yield page
            offset += len(page)
            if len(page) < self.page_size:
                return

    def fetch_geojson(self, dataset: str) -> bytes:
        url = f"https://{self.domain}/resource/{dataset}.geojson"
        return self._get(url, {"$limit": self.page_size}).content
