from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from storage.db.connection import get_conn
from dashboard.templating import templates

router = APIRouter()


@router.get("/watchlist", response_class=HTMLResponse)
def watchlist_page(request: Request) -> HTMLResponse:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT c.ticker, c.name, c.sector_custom, c.coverage_tier,
                   c.market_cap_usd,
                   (SELECT fiscal_period FROM financials_quarterly
                     WHERE ticker = c.ticker ORDER BY fiscal_period DESC LIMIT 1) AS last_period,
                   (SELECT revenue FROM financials_quarterly
                     WHERE ticker = c.ticker ORDER BY fiscal_period DESC LIMIT 1) AS last_revenue,
                   (SELECT net_income FROM financials_quarterly
                     WHERE ticker = c.ticker ORDER BY fiscal_period DESC LIMIT 1) AS last_ni,
                   (SELECT count(*) FROM theses
                     WHERE ticker = c.ticker AND current_status = 'active') AS active_theses
            FROM companies c
            ORDER BY c.coverage_tier NULLS LAST, c.market_cap_usd DESC NULLS LAST
            """
        )
        rows = cur.fetchall()

    return templates.TemplateResponse(
        request, "watchlist.html",
        {"request": request, "today": date.today().isoformat(), "rows": rows},
    )
