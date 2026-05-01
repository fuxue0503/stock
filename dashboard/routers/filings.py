from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse

from retrieval.rag import retrieve, write_prompt_file
from storage.db.connection import get_conn
from dashboard.templating import templates
from storage.settings import PROJECT_ROOT

router = APIRouter()


@router.get("/filings", response_class=HTMLResponse)
def filings_page(request: Request) -> HTMLResponse:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT f.ticker, f.form_type, f.filing_date, f.url, f.indexed_in_vector
            FROM filings f
            ORDER BY f.filing_date DESC
            LIMIT 30
            """
        )
        recent_filings = cur.fetchall()
        cur.execute("SELECT DISTINCT ticker FROM companies ORDER BY ticker")
        tickers = [r["ticker"] for r in cur.fetchall()]

    return templates.TemplateResponse(
        request, "filings.html",
        {
            "request": request,
            "today": date.today().isoformat(),
            "recent_filings": recent_filings,
            "tickers": tickers,
            "hits": None,
            "query": "",
            "selected_ticker": "",
            "prompt_file": None,
        },
    )


@router.post("/filings/search", response_class=HTMLResponse)
def filings_search(
    request: Request,
    query: str = Form(...),
    ticker: str = Form(""),
    top_k: int = Form(8),
) -> HTMLResponse:
    tickers = [t.strip().upper() for t in ticker.split(",") if t.strip()] or None
    hits = retrieve(query, ticker=tickers, top_k=top_k)

    prompt_path: Path | None = None
    if hits:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = "".join(c if c.isalnum() else "_" for c in query[:40]).strip("_")
        prompt_path = PROJECT_ROOT / "vault" / ".rag_queries" / f"{ts}_{slug}.md"
        write_prompt_file(query, hits, prompt_path)

    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """SELECT f.ticker, f.form_type, f.filing_date, f.url, f.indexed_in_vector
               FROM filings f ORDER BY f.filing_date DESC LIMIT 30"""
        )
        recent_filings = cur.fetchall()
        cur.execute("SELECT DISTINCT ticker FROM companies ORDER BY ticker")
        tickers_list = [r["ticker"] for r in cur.fetchall()]

    return templates.TemplateResponse(
        request, "filings.html",
        {
            "request": request,
            "today": date.today().isoformat(),
            "recent_filings": recent_filings,
            "tickers": tickers_list,
            "hits": hits,
            "query": query,
            "selected_ticker": ticker,
            "prompt_file": (
                str(prompt_path.relative_to(PROJECT_ROOT)) if prompt_path else None
            ),
        },
    )
