"""EIA Open Data v2 API 客户端.

API doc: https://www.eia.gov/opendata/documentation.php

PRD §6.5 把 EIA 列为 AI 起步赛道核心数据源 (电力 + 天然气).
v2 API 用 route 而非 series_id 模式. 我们这里同时支持:
- 旧 series_id 格式 'EIA:NG.RNGWHHD.D' (兼容 PRD §8.7 配置)
- 新 v2 endpoint
"""

from __future__ import annotations

from dataclasses import dataclass

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from storage.settings import get_settings


BASE_URL_V2 = "https://api.eia.gov/v2"


@dataclass(slots=True)
class EiaObservation:
    obs_date: str         # "YYYY-MM-DD" 或 "YYYY-MM"
    obs_value: float | None


# series_id → v2 route + frequency + 数据列名
# PRD §8.7 配置里出现的几个映射, 后续按需扩
_SERIES_MAP: dict[str, dict] = {
    # Henry Hub Natural Gas Spot Price (daily)
    "NG.RNGWHHD.D": {
        "route": "natural-gas/pri/fut/data/",
        "frequency": "daily",
        "facets": {"series": ["RNGWHHD"]},
        "data_col": "value",
    },
    # US Total Electricity Generation, monthly
    "ELEC.GEN.ALL-US-99.M": {
        "route": "electricity/electric-power-operational-data/data/",
        "frequency": "monthly",
        "facets": {"location": ["US"], "fueltypeid": ["ALL"], "sectorid": ["99"]},
        "data_col": "generation",
    },
    # US Avg Electricity Price (cents/kWh, monthly, all sectors)
    "ELEC.PRICE.US-ALL.M": {
        "route": "electricity/retail-sales/data/",
        "frequency": "monthly",
        "facets": {"stateid": ["US"], "sectorid": ["ALL"]},
        "data_col": "price",
    },
}


class EiaClient:
    def __init__(self) -> None:
        s = get_settings()
        s.require_keys("eia_api_key")
        self._key = s.eia_api_key
        self._client = httpx.Client(timeout=30.0)

    def __enter__(self) -> EiaClient:
        return self

    def __exit__(self, *args: object) -> None:
        self._client.close()

    @retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=2, max=20), reraise=True)
    def _get(self, route: str, params: dict) -> dict:
        params = {**params, "api_key": self._key}
        r = self._client.get(f"{BASE_URL_V2}/{route}", params=params)
        r.raise_for_status()
        return r.json()

    def observations(self, series_id: str, *, limit: int = 5000) -> list[EiaObservation]:
        """series_id 是 PRD 配置里的形式, 不带 'EIA:' 前缀."""
        if series_id not in _SERIES_MAP:
            raise KeyError(
                f"EIA series {series_id!r} not in mapping; "
                f"add to ingestion/macro/eia.py _SERIES_MAP"
            )
        spec = _SERIES_MAP[series_id]
        params: dict = {
            "frequency": spec["frequency"],
            "data[0]": spec["data_col"],
            "sort[0][column]": "period",
            "sort[0][direction]": "desc",
            "offset": 0,
            "length": limit,
        }
        for k, v in spec.get("facets", {}).items():
            for i, val in enumerate(v):
                params[f"facets[{k}][{i}]"] = val

        resp = self._get(spec["route"], params)
        rows = resp.get("response", {}).get("data", [])
        out: list[EiaObservation] = []
        for row in rows:
            period = row.get("period")
            val = row.get(spec["data_col"])
            if period is None:
                continue
            obs_value = None if val is None else float(val)
            obs_date = period if "-" in period else period  # YYYY-MM 或 YYYY-MM-DD 都直接保留
            out.append(EiaObservation(obs_date=obs_date, obs_value=obs_value))
        # 升序更符合下游使用
        return sorted(out, key=lambda x: x.obs_date)
