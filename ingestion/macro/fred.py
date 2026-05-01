"""FRED API 客户端 — 美联储经济数据库.

API doc: https://fred.stlouisfed.org/docs/api/fred/

我们只用最简的 series/observations endpoint, 拉指定 series 的全部历史观测值.
"""

from __future__ import annotations

from dataclasses import dataclass

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from storage.settings import get_settings


BASE_URL = "https://api.stlouisfed.org/fred"


@dataclass(slots=True)
class FredObservation:
    obs_date: str          # "YYYY-MM-DD"
    obs_value: float | None  # FRED 用 "." 表示缺失
    revision_date: str | None = None  # 真正的 PIT 需 ALFRED, 暂留空


class FredClient:
    """简单包装 FRED REST API."""

    def __init__(self) -> None:
        s = get_settings()
        s.require_keys("fred_api_key")
        self._key = s.fred_api_key
        self._client = httpx.Client(timeout=30.0)

    def __enter__(self) -> FredClient:
        return self

    def __exit__(self, *args: object) -> None:
        self._client.close()

    @retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=2, max=20), reraise=True)
    def _get(self, endpoint: str, params: dict) -> dict:
        params = {**params, "api_key": self._key, "file_type": "json"}
        r = self._client.get(f"{BASE_URL}/{endpoint}", params=params)
        r.raise_for_status()
        return r.json()

    def series_meta(self, series_id: str) -> dict:
        return self._get("series", {"series_id": series_id})

    def observations(
        self,
        series_id: str,
        *,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> list[FredObservation]:
        params: dict = {"series_id": series_id}
        if start_date:
            params["observation_start"] = start_date
        if end_date:
            params["observation_end"] = end_date
        data = self._get("series/observations", params)
        out: list[FredObservation] = []
        for obs in data.get("observations", []):
            v = obs.get("value", ".")
            obs_value = None if v in {".", ""} else float(v)
            out.append(FredObservation(obs_date=obs["date"], obs_value=obs_value))
        return out
