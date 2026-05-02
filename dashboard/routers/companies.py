from __future__ import annotations

from collections import defaultdict
from datetime import date

import yaml
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse

from dashboard.markdown_render import render_markdown_file
from dashboard.templating import templates
from ingestion.financials.yfinance_extras import (
    fetch_consensus,
    fetch_news,
    fetch_recommendation_summary,
    fetch_revenue_consensus,
)
from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

router = APIRouter()


def _load_sectors_meta() -> dict:
    return yaml.safe_load(
        (PROJECT_ROOT / "config" / "sectors.yaml").read_text(encoding="utf-8")
    )


@router.get("/companies", response_class=HTMLResponse)
def companies_index(request: Request) -> HTMLResponse:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT c.ticker, c.name, c.sector_custom, c.market_cap_usd, c.coverage_tier,
                   (SELECT count(*) FROM theses WHERE ticker = c.ticker AND current_status='active') AS active_theses,
                   (SELECT count(*) FROM filings WHERE ticker = c.ticker) AS n_filings,
                   (SELECT count(*) FROM filings WHERE ticker = c.ticker AND indexed_in_vector) AS n_indexed
            FROM companies c
            ORDER BY c.market_cap_usd DESC NULLS LAST
            """
        )
        rows = cur.fetchall()

    # Sector classification: 优先用 vault brief frontmatter (sub_sector)，回落到 universe.yaml 推断
    universe = yaml.safe_load((PROJECT_ROOT / "config" / "universe.yaml").read_text(encoding="utf-8"))
    sector_map: dict[str, str] = {}
    for sec, lst in (universe.get("tier_1") or {}).items():
        for c in lst:
            sector_map[c["ticker"]] = sec
    for sec, tickers in (universe.get("tier_2") or {}).items():
        for t in tickers:
            sector_map.setdefault(t, sec)

    sectors_meta = _load_sectors_meta().get("sectors", {})
    grouped: dict[str, list] = defaultdict(list)
    unclassified: list = []

    for r in rows:
        brief_path = PROJECT_ROOT / "vault" / "companies" / f"{r['ticker']}.md"
        meta, _ = render_markdown_file(brief_path) if brief_path.exists() else ({}, "")
        sector = meta.get("sub_sector") or sector_map.get(r["ticker"])
        enriched = {**r, "has_brief": brief_path.exists(), "sector": sector}
        if sector:
            grouped[sector].append(enriched)
        else:
            unclassified.append(enriched)

    sector_blocks = []
    for sid in ["ai_models", "ai_apps", "ai_hardware", "power"]:
        if sid not in grouped:
            continue
        meta = sectors_meta.get(sid, {})
        sector_blocks.append({
            "id": sid,
            "name": meta.get("name", sid),
            "name_zh": meta.get("name_zh", ""),
            "rows": grouped[sid],
        })
    # 兜底：其他赛道
    for sid, rows_ in grouped.items():
        if sid in {"ai_models", "ai_apps", "ai_hardware", "power"}:
            continue
        sector_blocks.append({
            "id": sid, "name": sid, "name_zh": "",
            "rows": rows_,
        })

    return templates.TemplateResponse(
        request, "companies_list.html",
        {
            "today": date.today().isoformat(),
            "sector_blocks": sector_blocks,
            "unclassified": unclassified,
            "total": len(rows),
        },
    )


@router.get("/companies/{ticker}", response_class=HTMLResponse)
def company_detail(request: Request, ticker: str) -> HTMLResponse:
    ticker = ticker.upper()
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM companies WHERE ticker = %s", (ticker,))
        company = cur.fetchone()
        if not company:
            raise HTTPException(404, f"ticker {ticker} not in DB; run `equity ingest --ticker {ticker}`")

        cur.execute(
            """
            SELECT fiscal_period, period_end_date, revenue, gross_profit,
                   operating_income, net_income, capex, free_cash_flow
            FROM financials_quarterly WHERE ticker = %s
            ORDER BY fiscal_period DESC LIMIT 8
            """,
            (ticker,),
        )
        financials = cur.fetchall()

        cur.execute(
            """
            SELECT thesis_id, thesis_type, thesis_text, current_status, written_date, last_review_date
            FROM theses WHERE ticker = %s ORDER BY thesis_id
            """,
            (ticker,),
        )
        theses = cur.fetchall()

        cur.execute(
            """
            SELECT note_id, title, publish_date, sentiment, summary, url
            FROM analyst_notes
            WHERE %s = ANY(tickers_mentioned) AND summary IS NOT NULL
            ORDER BY publish_date DESC NULLS LAST LIMIT 10
            """,
            (ticker,),
        )
        analyst_notes = cur.fetchall()

        # bull/bear sentiment 计数
        cur.execute(
            """
            SELECT sentiment, count(*) AS n
            FROM analyst_notes
            WHERE %s = ANY(tickers_mentioned) AND summary IS NOT NULL
            GROUP BY sentiment
            """,
            (ticker,),
        )
        sentiment_counts = {r["sentiment"]: r["n"] for r in cur.fetchall()}

        cur.execute(
            """
            SELECT filing_id, form_type, filing_date, period_of_report, url, indexed_in_vector
            FROM filings WHERE ticker = %s ORDER BY filing_date DESC LIMIT 10
            """,
            (ticker,),
        )
        recent_filings = cur.fetchall()

    brief_path = PROJECT_ROOT / "vault" / "companies" / f"{ticker}.md"
    meta, brief_html = render_markdown_file(brief_path)

    # News: prefer DB, fallback to live yfinance if DB empty for this ticker
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT title, publisher, publish_time, url, related_tickers,
                   priority_score, priority_band, priority_signals
            FROM news WHERE %s = ANY(related_tickers)
            ORDER BY priority_score DESC NULLS LAST, publish_time DESC NULLS LAST LIMIT 15
            """,
            (ticker,),
        )
        news_db = list(cur.fetchall())
    if news_db:
        news = news_db
        news_source = "db"
    else:
        news = fetch_news(ticker, limit=10)
        news_source = "live"

    eps_consensus = fetch_consensus(ticker)
    rev_consensus = fetch_revenue_consensus(ticker)
    reco = fetch_recommendation_summary(ticker)

    # Sector mapping for accent color
    universe = yaml.safe_load((PROJECT_ROOT / "config" / "universe.yaml").read_text(encoding="utf-8"))
    sector_id = None
    for sec, lst in (universe.get("tier_1") or {}).items():
        if any(c["ticker"] == ticker for c in lst):
            sector_id = sec
            break
    if not sector_id:
        for sec, tickers in (universe.get("tier_2") or {}).items():
            if ticker in tickers:
                sector_id = sec
                break
    sector_id = sector_id or meta.get("sub_sector")

    # Trend series for charts (oldest → newest)
    trend = list(reversed(financials))
    trend_labels = [r["fiscal_period"] for r in trend]
    def _to_b(rows, key):
        return [round(float(r[key]) / 1e9, 2) if r[key] is not None else None for r in rows]
    trend_data = {
        "labels": trend_labels,
        "revenue": _to_b(trend, "revenue"),
        "operating_income": _to_b(trend, "operating_income"),
        "net_income": _to_b(trend, "net_income"),
        "capex": _to_b(trend, "capex"),
        "free_cash_flow": _to_b(trend, "free_cash_flow"),
    }

    # KPIs (latest quarter + YoY where possible)
    latest = financials[0] if financials else None
    year_ago = financials[4] if len(financials) >= 5 else None

    def _yoy(curr_key, prev_key=None):
        prev_key = prev_key or curr_key
        if not (latest and year_ago):
            return None
        c = latest[curr_key]; p = year_ago[prev_key]
        if c is None or p is None or float(p) == 0:
            return None
        return (float(c) - float(p)) / abs(float(p))

    kpis = {
        "revenue": {
            "value": float(latest["revenue"]) if latest and latest["revenue"] else None,
            "yoy": _yoy("revenue"),
            "label": "Revenue (latest Q)",
        },
        "op_margin": {
            "value": (float(latest["operating_income"]) / float(latest["revenue"]))
                if (latest and latest["operating_income"] and latest["revenue"]) else None,
            "yoy": None,
            "label": "Op Margin",
            "is_pct": True,
        },
        "net_income": {
            "value": float(latest["net_income"]) if latest and latest["net_income"] else None,
            "yoy": _yoy("net_income"),
            "label": "Net Income",
        },
        "capex": {
            "value": float(latest["capex"]) if latest and latest["capex"] else None,
            "yoy": _yoy("capex"),
            "label": "Capex",
        },
    }

    return templates.TemplateResponse(
        request, "company_detail.html",
        {
            "today": date.today().isoformat(),
            "ticker": ticker,
            "company": company,
            "sector_id": sector_id,
            "financials": financials,
            "trend_data": trend_data,
            "kpis": kpis,
            "theses": theses,
            "analyst_notes": analyst_notes,
            "sentiment_counts": sentiment_counts,
            "recent_filings": recent_filings,
            "brief_meta": meta,
            "brief_html": brief_html,
            "has_brief": brief_path.exists(),
            "news": news,
            "news_source": news_source,
            "eps_consensus": eps_consensus,
            "rev_consensus": rev_consensus,
            "reco": reco,
        },
    )
