"""从 config/analyst_sources.yaml 拉 RSS 源 → analyst_notes 表 (raw_text only)."""

from __future__ import annotations

from pathlib import Path

import feedparser
import httpx
import yaml
from rich.console import Console
from tenacity import retry, stop_after_attempt, wait_exponential

from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _fetch_rss(url: str) -> bytes:
    headers = {"User-Agent": "EquityResearchBot/0.1 (personal use)"}
    with httpx.Client(timeout=20.0, headers=headers, follow_redirects=True) as c:
        r = c.get(url)
        r.raise_for_status()
        return r.content


def _ensure_source(name: str, type_: str, rss: str, lang: str, quality: int, tickers: list) -> int:
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO analyst_sources (source_name, source_type, url, rss_url, language, quality_score, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (source_name) DO UPDATE SET
              source_type = EXCLUDED.source_type, rss_url = EXCLUDED.rss_url,
              language = EXCLUDED.language, quality_score = EXCLUDED.quality_score
            RETURNING source_id
            """,
            (name, type_, rss, rss, lang, quality, f"covers tickers={tickers}"),
        )
        return cur.fetchone()["source_id"]


def _insert_note(source_id: int, entry: dict) -> bool:
    title = entry.get("title", "")
    url = entry.get("link", "")
    if not url:
        return False
    pub = entry.get("published_parsed") or entry.get("updated_parsed")
    pub_date = None
    if pub:
        from datetime import datetime
        pub_date = datetime(*pub[:6]).date()
    raw = entry.get("summary") or entry.get("description") or title
    author = (entry.get("author") or entry.get("authors", [{}])[0].get("name", "") if entry.get("authors") else "")[:100]
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO analyst_notes (source_id, title, author, publish_date, url, raw_text)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (url) DO NOTHING
            """,
            (source_id, title[:500], author, pub_date, url, raw[:50000]),
        )
        return bool(cur.rowcount)


def pull_all_sources() -> None:
    cfg = yaml.safe_load(
        (PROJECT_ROOT / "config" / "analyst_sources.yaml").read_text(encoding="utf-8")
    )
    n_total_sources, n_total_new = 0, 0
    for s in cfg.get("sources", []):
        try:
            console.print(f"[cyan]→ {s['name']}[/cyan]")
            sid = _ensure_source(
                s["name"], s.get("type", "newsletter"), s["rss"],
                s.get("lang", "en"), s.get("quality", 3), s.get("tickers", []),
            )
            content = _fetch_rss(s["rss"])
            feed = feedparser.parse(content)
            new_in_source = 0
            for entry in feed.entries[:30]:  # 只取最近 30 篇
                if _insert_note(sid, entry):
                    new_in_source += 1
            console.print(f"  [green]✓ {new_in_source} new[/green] (feed had {len(feed.entries)})")
            n_total_new += new_in_source
            n_total_sources += 1
        except Exception as e:  # noqa: BLE001
            console.print(f"  [red]✗ {s['name']}: {e}[/red]")
    console.print(f"\n[bold]done — {n_total_sources} sources processed, {n_total_new} new notes[/bold]")
