"""yfinance news → news table.

CLI: equity news-pull [--ticker NVDA | --all]
"""

from __future__ import annotations

from rich.console import Console

from ingestion.financials.yfinance_extras import fetch_news
from ingestion.news.scoring import score_news
from storage.db.connection import get_conn

console = Console()


def pull_for_ticker(ticker: str, limit: int = 20) -> int:
    items = fetch_news(ticker, limit=limit)
    if not items:
        return 0
    import json
    n = 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for it in items:
            if not it.url:
                continue
            tickers = list(set([ticker] + (it.related_tickers or [])))
            sc = score_news(it.title or "", it.publisher, it.publish_time, tickers)
            cur.execute(
                """
                INSERT INTO news (title, publisher, publish_time, url, related_tickers, source,
                                  priority_score, priority_band, priority_signals)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                ON CONFLICT (url) DO UPDATE SET
                  related_tickers = (
                    SELECT array_agg(DISTINCT t) FROM unnest(news.related_tickers || EXCLUDED.related_tickers) AS t
                  ),
                  priority_score = EXCLUDED.priority_score,
                  priority_band = EXCLUDED.priority_band,
                  priority_signals = EXCLUDED.priority_signals
                """,
                (it.title[:500], (it.publisher or "")[:100], it.publish_time, it.url, tickers, "yfinance",
                 sc.score, sc.band, json.dumps(sc.signals)),
            )
            if cur.rowcount:
                n += 1
    return n


def rescore_all() -> int:
    """重新打分所有已入库 news, 用于 scoring 算法升级后批量回填."""
    import json
    n = 0
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT news_id, title, publisher, publish_time, related_tickers FROM news")
        rows = list(cur.fetchall())
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for r in rows:
            sc = score_news(r["title"] or "", r["publisher"], r["publish_time"], r["related_tickers"] or [])
            cur.execute(
                """UPDATE news SET priority_score = %s, priority_band = %s, priority_signals = %s::jsonb
                   WHERE news_id = %s""",
                (sc.score, sc.band, json.dumps(sc.signals), r["news_id"]),
            )
            n += 1
    return n


def pull_all_companies() -> dict:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT ticker FROM companies ORDER BY ticker")
        tickers = [r["ticker"] for r in cur.fetchall()]

    summary: dict[str, int] = {}
    for t in tickers:
        try:
            n = pull_for_ticker(t, limit=15)
            summary[t] = n
            console.print(f"  {t}: {n} new")
        except Exception as e:  # noqa: BLE001
            console.print(f"  [red]{t}: {e}[/red]")
    total_new = sum(summary.values())
    console.print(f"\n[green]✓ {total_new} new news rows across {len(tickers)} tickers[/green]")
    return summary
