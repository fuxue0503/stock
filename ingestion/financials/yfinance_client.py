"""yfinance 兜底 — 行情 + 市值 + 简单财务字段.

PRD §5.1 把 yfinance 列为不稳定但够用的备份源.
我们只用来拉:
- market_cap (回写 companies.market_cap_usd)
- 复权日线收盘 (后续阶段二画 chart 用)
"""

from __future__ import annotations

from rich.console import Console

import yfinance as yf

from storage.db.connection import get_conn

console = Console()


def update_market_cap(ticker: str) -> float | None:
    t = yf.Ticker(ticker)
    info = t.info  # 这个调用偶尔抛 / 返回不全, 容忍
    cap = info.get("marketCap")
    if cap is None:
        console.print(f"[yellow]yfinance: marketCap missing for {ticker}[/yellow]")
        return None
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE companies SET market_cap_usd = %s, updated_at = NOW() WHERE ticker = %s",
            (cap, ticker),
        )
    console.print(f"  yfinance: {ticker} market_cap = ${cap/1e9:.1f}B")
    return float(cap)


def fetch_recent_close(ticker: str, *, days: int = 90):
    """返回 DataFrame (索引为日期, 列含 Close). 仅给后续 dashboard 使用."""
    t = yf.Ticker(ticker)
    return t.history(period=f"{days}d")
