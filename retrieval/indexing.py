"""把 DB 里 filings / transcripts 的全文抓下来 → chunk → embed → Qdrant.

调用入口:
  index_filings_for_ticker('NVDA', forms=['10-K','10-Q'], limit=4)
"""

from __future__ import annotations

from rich.console import Console

from ingestion.edgar.text_fetcher import fetch_filing_text, split_by_items
from retrieval.chunking import chunk_filing_sections
from retrieval.embeddings import embed
from retrieval.vector_store import ensure_collection, upsert_chunks
from storage.db.connection import get_conn

console = Console()


def _fetch_unindexed_filings(ticker: str, forms: list[str], limit: int) -> list[dict]:
    placeholders = ",".join(["%s"] * len(forms))
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            f"""
            SELECT filing_id, ticker, form_type, filing_date, period_of_report, url
            FROM filings
            WHERE ticker = %s
              AND form_type IN ({placeholders})
              AND COALESCE(indexed_in_vector, FALSE) = FALSE
              AND url IS NOT NULL
            ORDER BY filing_date DESC
            LIMIT %s
            """,
            (ticker, *forms, limit),
        )
        return list(cur.fetchall())


def _mark_indexed(filing_ids: list[str]) -> None:
    if not filing_ids:
        return
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            "UPDATE filings SET indexed_in_vector = TRUE, parsed_at = NOW() "
            "WHERE filing_id = ANY(%s)",
            (filing_ids,),
        )


def index_filings_for_ticker(
    ticker: str,
    *,
    forms: list[str] | None = None,
    limit: int = 4,
) -> dict:
    """抓 + 切 + embed + Qdrant. 返回 {filings: N, chunks: M}."""
    forms = forms or ["10-K", "10-Q"]
    ticker = ticker.upper()
    ensure_collection()

    rows = _fetch_unindexed_filings(ticker, forms, limit)
    if not rows:
        console.print(f"[yellow]{ticker}: no unindexed filings (forms={forms})[/yellow]")
        return {"filings": 0, "chunks": 0}

    all_chunks = []
    indexed_ids: list[str] = []

    for r in rows:
        url = r["url"]
        console.print(
            f"[cyan]→ {r['ticker']} {r['form_type']} {r['filing_date']} "
            f"{url.split('/')[-1]}[/cyan]"
        )
        try:
            text = fetch_filing_text(url)
        except Exception as e:  # noqa: BLE001
            console.print(f"  [red]fetch failed: {e}[/red]")
            continue
        sections = split_by_items(text)
        console.print(f"  parsed: {len(sections)} sections, {len(text):,} chars")

        base_meta = {
            "ticker": r["ticker"],
            "source_type": r["form_type"],
            "source_id": r["filing_id"],
            "date": str(r["filing_date"]),
            "period_of_report": str(r["period_of_report"]) if r["period_of_report"] else "",
            "language": "en",
            "url": url,
        }
        chunks = chunk_filing_sections(sections, base_metadata=base_meta)
        all_chunks.extend(chunks)
        indexed_ids.append(r["filing_id"])
        console.print(f"  → {len(chunks)} chunks queued")

    if not all_chunks:
        return {"filings": 0, "chunks": 0}

    console.print(f"\n[cyan]embedding {len(all_chunks)} chunks (bge-m3, may take a while)...[/cyan]")
    vectors = embed([c.text for c in all_chunks])
    n = upsert_chunks(all_chunks, vectors)
    _mark_indexed(indexed_ids)
    console.print(f"[green]✓ {len(indexed_ids)} filings → {n} chunks → Qdrant[/green]")
    return {"filings": len(indexed_ids), "chunks": n}
