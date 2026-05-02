from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse

from dashboard.markdown_render import render_markdown_file
from dashboard.templating import templates
from generation.compare import run_compare
from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

router = APIRouter()


def _load_sectors() -> dict:
    return yaml.safe_load(
        (PROJECT_ROOT / "config" / "sectors.yaml").read_text(encoding="utf-8")
    )


def _load_universe() -> dict:
    return yaml.safe_load(
        (PROJECT_ROOT / "config" / "universe.yaml").read_text(encoding="utf-8")
    )


@router.get("/sectors", response_class=HTMLResponse)
def sectors_index(request: Request) -> HTMLResponse:
    cfg = _load_sectors()
    universe = _load_universe()
    sectors_view = []
    for sid, meta in cfg.get("sectors", {}).items():
        t1 = [c["ticker"] for c in (universe.get("tier_1") or {}).get(sid, [])]
        t2 = (universe.get("tier_2") or {}).get(sid, [])
        doc_path = PROJECT_ROOT / "vault" / "sectors" / meta["vault_doc"]
        sectors_view.append({
            "id": sid,
            "name": meta.get("name", sid),
            "name_zh": meta.get("name_zh", ""),
            "description": (meta.get("description") or "").strip(),
            "key_kpis": meta.get("key_kpis", []),
            "core_risks": meta.get("core_risks", []),
            "tier_1": t1,
            "tier_2": t2,
            "has_doc": doc_path.exists(),
        })
    return templates.TemplateResponse(
        request, "sectors_list.html",
        {"today": date.today().isoformat(), "sectors": sectors_view},
    )


@router.get("/sectors/{sector_id}", response_class=HTMLResponse)
def sector_detail(request: Request, sector_id: str) -> HTMLResponse:
    cfg = _load_sectors()
    if sector_id not in cfg.get("sectors", {}):
        raise HTTPException(404, f"sector {sector_id!r} not in config/sectors.yaml")

    meta = cfg["sectors"][sector_id]
    universe = _load_universe()
    t1 = [c["ticker"] for c in (universe.get("tier_1") or {}).get(sector_id, [])]
    t2 = (universe.get("tier_2") or {}).get(sector_id, [])

    # 渲染 sector landscape markdown (vault/sectors/<...>.md)
    doc_path = PROJECT_ROOT / "vault" / "sectors" / meta["vault_doc"]
    fm, doc_html = render_markdown_file(doc_path)

    # 拉 T1 公司基本信息
    t1_rows = []
    if t1:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT c.ticker, c.name, c.market_cap_usd,
                       (SELECT fiscal_period FROM financials_quarterly
                         WHERE ticker = c.ticker ORDER BY fiscal_period DESC LIMIT 1) AS last_period,
                       (SELECT revenue FROM financials_quarterly
                         WHERE ticker = c.ticker ORDER BY fiscal_period DESC LIMIT 1) AS last_revenue,
                       (SELECT count(*) FROM theses WHERE ticker = c.ticker AND current_status='active') AS active_theses
                FROM companies c
                WHERE c.ticker = ANY(%s)
                ORDER BY c.market_cap_usd DESC NULLS LAST
                """,
                (t1,),
            )
            t1_rows = cur.fetchall()

    # 跨公司 compare table (HTML 形式)
    in_db = [r["ticker"] for r in t1_rows]
    compare_html = ""
    if len(in_db) >= 1:
        try:
            tbl = run_compare(",".join(in_db), "revenue,gross_margin,operating_margin", quarters=4)
            # rich.Table → console-rendered string; for HTML we'll build inline
            compare_html = _render_compare_html(in_db)
        except Exception:  # noqa: BLE001
            compare_html = ""

    # 关联宏观 thesis
    related_macro = []
    if fm.get("linked_macro_theses"):
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT macro_thesis_id, title, current_status, last_review_date "
                "FROM macro_theses WHERE title = ANY(%s)",
                (fm["linked_macro_theses"],),
            )
            related_macro = cur.fetchall()

    # Sector-level news aggregation (T1 + T2 tickers)
    all_tickers = list(set(t1 + t2))
    news_rows: list = []
    if all_tickers:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT title, publisher, publish_time, url, related_tickers,
                       priority_score, priority_band, priority_signals
                FROM news WHERE related_tickers && %s
                ORDER BY priority_score DESC NULLS LAST, publish_time DESC NULLS LAST
                LIMIT 30
                """,
                (all_tickers,),
            )
            news_rows = list(cur.fetchall())

    return templates.TemplateResponse(
        request, "sector_detail.html",
        {
            "today": date.today().isoformat(),
            "sector_id": sector_id,
            "meta": meta,
            "doc_html": doc_html,
            "doc_meta": fm,
            "t1": t1,
            "t2": t2,
            "t1_rows": t1_rows,
            "compare_html": compare_html,
            "related_macro": related_macro,
            "has_doc": doc_path.exists(),
            "news": news_rows,
        },
    )


def _render_compare_html(tickers: list[str], quarters: int = 4) -> str:
    """轻量 HTML 表格 — 重用 generation.compare 里的 fetch_metrics 但自渲染."""
    from generation.compare import fetch_metrics, fmt_value

    metrics = ["revenue", "gross_margin", "operating_margin"]
    cells = fetch_metrics(tickers, metrics, quarters)
    cell_map = {(c.ticker, c.fiscal_period, c.metric): c.value for c in cells}
    periods = sorted({c.fiscal_period for c in cells}, reverse=True)

    head = ['<thead><tr class="text-zinc-400 border-b border-zinc-800">']
    head.append('<th class="text-left py-1 px-2">Period</th>')
    for t in tickers:
        for m in metrics:
            head.append(f'<th class="text-right px-2">{t}<br><span class="text-xs">{m}</span></th>')
    head.append("</tr></thead>")

    body = ['<tbody>']
    for p in periods:
        body.append('<tr class="border-b border-zinc-900">')
        body.append(f'<td class="py-1 px-2 font-mono text-zinc-400">{p}</td>')
        for t in tickers:
            for m in metrics:
                body.append(
                    f'<td class="text-right px-2">{fmt_value(m, cell_map.get((t, p, m)))}</td>'
                )
        body.append("</tr>")
    body.append("</tbody>")

    return f'<table class="w-full text-sm">{"".join(head)}{"".join(body)}</table>'
