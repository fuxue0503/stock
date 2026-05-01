from __future__ import annotations

from datetime import date, timedelta

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from storage.db.connection import get_conn
from dashboard.templating import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def today_page(request: Request) -> HTMLResponse:
    today = date.today()
    horizon_end = today + timedelta(days=14)

    with get_conn() as conn, conn.cursor() as cur:
        # 最近 8-K + 关键 filings
        cur.execute(
            """
            SELECT ticker, form_type, filing_date, period_of_report, url
            FROM filings
            WHERE form_type IN ('8-K', '10-K', '10-Q')
              AND filing_date >= %s
            ORDER BY filing_date DESC
            LIMIT 30
            """,
            (today - timedelta(days=14),),
        )
        recent_filings = cur.fetchall()

        # 即将到来的事件
        cur.execute(
            """
            SELECT event_type, event_date, ticker, description
            FROM events
            WHERE event_date BETWEEN %s AND %s
            ORDER BY event_date
            LIMIT 30
            """,
            (today, horizon_end),
        )
        upcoming = cur.fetchall()

        # 最近 thesis 验证 (review)
        cur.execute(
            """
            SELECT tr.review_date, tr.fiscal_period, tr.verdict,
                   t.ticker, t.thesis_type, tr.review_id
            FROM thesis_reviews tr JOIN theses t ON t.thesis_id = tr.thesis_id
            ORDER BY tr.review_date DESC NULLS LAST, tr.review_id DESC
            LIMIT 10
            """
        )
        recent_reviews = cur.fetchall()

        # 关键宏观最新值
        cur.execute(
            """
            SELECT ms.series_id, ms.series_name,
                   (SELECT obs_value FROM macro_observations
                     WHERE series_id = ms.series_id ORDER BY obs_date DESC LIMIT 1) AS latest,
                   (SELECT obs_date FROM macro_observations
                     WHERE series_id = ms.series_id ORDER BY obs_date DESC LIMIT 1) AS latest_date
            FROM macro_series ms
            WHERE ms.series_id IN (
                'FRED:DGS10','FRED:T10Y2Y','FRED:CPIAUCSL','FRED:UNRATE',
                'EIA:NG.RNGWHHD.D','EIA:ELEC.PRICE.US-ALL.M'
            )
            ORDER BY ms.series_id
            """
        )
        macro_top = cur.fetchall()

    return templates.TemplateResponse(
        request, "today.html",
        {
            "request": request,
            "today": today.isoformat(),
            "recent_filings": recent_filings,
            "upcoming": upcoming,
            "recent_reviews": recent_reviews,
            "macro_top": macro_top,
        },
    )
