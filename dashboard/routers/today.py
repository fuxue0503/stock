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

        cur.execute(
            """
            SELECT obs_date, obs_value
            FROM macro_observations
            WHERE series_id = 'CUSTOM:hyperscaler_capex'
            ORDER BY obs_date
            """
        )
        capex_rows = cur.fetchall()

    hyperscaler_capex = None
    if capex_rows:
        latest = capex_rows[-1]
        target = latest["obs_date"] - timedelta(days=350)
        prior = None
        for r in capex_rows[:-1]:
            if r["obs_date"] <= target + timedelta(days=30) and r["obs_date"] >= target - timedelta(days=30):
                prior = r
                break
        yoy = None
        if prior and prior["obs_value"]:
            yoy = (float(latest["obs_value"]) - float(prior["obs_value"])) / float(prior["obs_value"])
        hyperscaler_capex = {
            "latest": float(latest["obs_value"]),
            "latest_date": str(latest["obs_date"]),
            "yoy": yoy,
            "n_quarters": len(capex_rows),
            "points": [
                {"date": str(r["obs_date"]), "value": float(r["obs_value"])}
                for r in capex_rows
            ],
        }

    # Top priority news (last 7 days, score >= 50)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT title, publisher, publish_time, url, related_tickers,
                   priority_score, priority_band, priority_signals
            FROM news
            WHERE COALESCE(publish_time, NOW()) >= NOW() - INTERVAL '7 days'
              AND priority_score >= 50
            ORDER BY priority_score DESC, publish_time DESC NULLS LAST
            LIMIT 12
            """
        )
        top_news = cur.fetchall()

    return templates.TemplateResponse(
        request, "today.html",
        {
            "request": request,
            "today": today.isoformat(),
            "recent_filings": recent_filings,
            "upcoming": upcoming,
            "recent_reviews": recent_reviews,
            "macro_top": macro_top,
            "hyperscaler_capex": hyperscaler_capex,
            "top_news": top_news,
        },
    )
