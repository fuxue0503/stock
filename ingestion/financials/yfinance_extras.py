"""yfinance 扩展数据 — 新闻 / 下季 consensus 估值 / 推荐评级.

不入 DB, 由 dashboard 路由直接 live 调用. yfinance 偶尔抽风, 全部包 try/except.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache

import yfinance as yf


@dataclass(slots=True)
class NewsItem:
    title: str
    publisher: str
    publish_time: datetime | None
    url: str
    related_tickers: list[str]


@dataclass(slots=True)
class ConsensusEstimate:
    period: str        # 'currentQuarter' / 'nextQuarter' / 'currentYear' / 'nextYear'
    n_analysts: int | None
    avg_estimate: float | None
    low: float | None
    high: float | None
    year_ago: float | None
    growth: float | None  # YoY


@lru_cache(maxsize=64)
def _ticker(symbol: str) -> yf.Ticker:
    return yf.Ticker(symbol.upper())


def fetch_news(symbol: str, limit: int = 8) -> list[NewsItem]:
    try:
        items = _ticker(symbol).news or []
    except Exception:
        return []

    out: list[NewsItem] = []
    for item in items[:limit]:
        # yfinance v0.2.x: items may have nested 'content' dict
        content = item.get("content") or item
        title = content.get("title") or item.get("title", "")
        if not title:
            continue
        provider = (content.get("provider") or {}).get("displayName") if isinstance(content.get("provider"), dict) else item.get("publisher", "")
        url_field = content.get("clickThroughUrl") or content.get("canonicalUrl") or {}
        url = url_field.get("url", "") if isinstance(url_field, dict) else (item.get("link") or "")
        pub = content.get("pubDate") or content.get("displayTime")
        publish_time = None
        if pub:
            try:
                publish_time = datetime.fromisoformat(pub.replace("Z", "+00:00"))
            except ValueError:
                publish_time = None
        elif "providerPublishTime" in item:
            publish_time = datetime.fromtimestamp(item["providerPublishTime"])
        related = item.get("relatedTickers", []) or []
        out.append(NewsItem(
            title=title, publisher=provider or "", publish_time=publish_time,
            url=url, related_tickers=related,
        ))
    return out


def fetch_consensus(symbol: str) -> dict[str, ConsensusEstimate]:
    """返回 currentQuarter/nextQuarter/currentYear/nextYear 4 期 EPS estimate."""
    out: dict[str, ConsensusEstimate] = {}
    try:
        df = _ticker(symbol).earnings_estimate
    except Exception:
        return out
    if df is None or getattr(df, "empty", True):
        return out

    label_map = {"0q": "currentQuarter", "+1q": "nextQuarter", "0y": "currentYear", "+1y": "nextYear"}
    for label_key, period_name in label_map.items():
        if label_key not in df.index:
            continue
        row = df.loc[label_key]
        out[period_name] = ConsensusEstimate(
            period=period_name,
            n_analysts=int(row.get("numberOfAnalysts")) if row.get("numberOfAnalysts") and not _isnan(row.get("numberOfAnalysts")) else None,
            avg_estimate=_safe_float(row.get("avg")),
            low=_safe_float(row.get("low")),
            high=_safe_float(row.get("high")),
            year_ago=_safe_float(row.get("yearAgoEps")),
            growth=_safe_float(row.get("growth")),
        )
    return out


def fetch_revenue_consensus(symbol: str) -> dict[str, ConsensusEstimate]:
    """返回 currentQuarter/nextQuarter 收入 estimate (USD)."""
    out: dict[str, ConsensusEstimate] = {}
    try:
        df = _ticker(symbol).revenue_estimate
    except Exception:
        return out
    if df is None or getattr(df, "empty", True):
        return out

    label_map = {"0q": "currentQuarter", "+1q": "nextQuarter", "0y": "currentYear", "+1y": "nextYear"}
    for label_key, period_name in label_map.items():
        if label_key not in df.index:
            continue
        row = df.loc[label_key]
        out[period_name] = ConsensusEstimate(
            period=period_name,
            n_analysts=int(row.get("numberOfAnalysts")) if row.get("numberOfAnalysts") and not _isnan(row.get("numberOfAnalysts")) else None,
            avg_estimate=_safe_float(row.get("avg")),
            low=_safe_float(row.get("low")),
            high=_safe_float(row.get("high")),
            year_ago=_safe_float(row.get("yearAgoRevenue")),
            growth=_safe_float(row.get("growth")),
        )
    return out


def fetch_recommendation_summary(symbol: str) -> dict | None:
    """yfinance recommendations: strongBuy/buy/hold/sell/strongSell counts."""
    try:
        df = _ticker(symbol).recommendations
    except Exception:
        return None
    if df is None or getattr(df, "empty", True):
        return None
    # df 索引一般是 0m/-1m/-2m/-3m, 取最近一行
    row = df.iloc[0] if len(df) else None
    if row is None:
        return None
    out = {}
    for col in ("strongBuy", "buy", "hold", "sell", "strongSell"):
        if col in row:
            v = row[col]
            try:
                out[col] = int(v) if not _isnan(v) else 0
            except (TypeError, ValueError):
                out[col] = 0
    out["period"] = str(row.name) if row.name else "0m"
    return out


def _safe_float(v) -> float | None:
    try:
        if v is None:
            return None
        f = float(v)
        return None if (f != f) else f  # NaN check
    except (TypeError, ValueError):
        return None


def _isnan(v) -> bool:
    try:
        return float(v) != float(v)
    except (TypeError, ValueError):
        return True
