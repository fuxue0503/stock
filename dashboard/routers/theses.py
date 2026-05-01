from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from storage.db.connection import get_conn
from dashboard.templating import templates

router = APIRouter()


@router.get("/theses", response_class=HTMLResponse)
def theses_page(request: Request) -> HTMLResponse:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT thesis_id, ticker, thesis_type, written_date, current_status,
                   last_review_date, thesis_text
            FROM theses
            ORDER BY thesis_id
            """
        )
        company = cur.fetchall()
        cur.execute(
            """
            SELECT macro_thesis_id AS id, title, written_date, current_status,
                   last_review_date, thesis_text, related_sectors, related_series
            FROM macro_theses
            ORDER BY macro_thesis_id
            """
        )
        macro = cur.fetchall()
        cur.execute(
            """
            SELECT tr.review_date, tr.fiscal_period, tr.verdict, tr.evidence,
                   t.ticker, t.thesis_id
            FROM thesis_reviews tr JOIN theses t ON t.thesis_id = tr.thesis_id
            ORDER BY tr.review_date DESC NULLS LAST, tr.review_id DESC
            LIMIT 30
            """
        )
        reviews = cur.fetchall()

    return templates.TemplateResponse(
        request, "theses.html",
        {
            "request": request,
            "today": date.today().isoformat(),
            "company_theses": company,
            "macro_theses": macro,
            "reviews": reviews,
        },
    )
