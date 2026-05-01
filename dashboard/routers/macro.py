from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from storage.db.connection import get_conn
from dashboard.templating import templates
from storage.settings import PROJECT_ROOT

router = APIRouter()


@router.get("/macro", response_class=HTMLResponse)
def macro_page(request: Request) -> HTMLResponse:
    cfg = yaml.safe_load(
        (PROJECT_ROOT / "config" / "macro_indicators.yaml").read_text(encoding="utf-8")
    )

    themes_view = []
    with get_conn() as conn, conn.cursor() as cur:
        for theme_name, series in cfg.get("themes", {}).items():
            rows = []
            for s in series:
                sid = s["id"]
                cur.execute(
                    """
                    WITH latest AS (
                        SELECT obs_value, obs_date
                        FROM macro_observations
                        WHERE series_id = %s ORDER BY obs_date DESC LIMIT 1
                    ),
                    prior AS (
                        SELECT obs_value FROM macro_observations
                        WHERE series_id = %s ORDER BY obs_date DESC OFFSET 1 LIMIT 1
                    )
                    SELECT (SELECT obs_value FROM latest) AS latest,
                           (SELECT obs_date  FROM latest) AS latest_date,
                           (SELECT obs_value FROM prior)  AS prior
                    """,
                    (sid, sid),
                )
                d = cur.fetchone() or {}
                rows.append({
                    "id": sid,
                    "name": s.get("name", sid),
                    "freq": s.get("freq", ""),
                    "latest": d.get("latest"),
                    "latest_date": d.get("latest_date"),
                    "prior": d.get("prior"),
                })
            themes_view.append({"name": theme_name, "rows": rows})

        cur.execute(
            """
            SELECT macro_thesis_id AS id, title, current_status, last_review_date,
                   related_sectors, related_series
            FROM macro_theses
            ORDER BY macro_thesis_id
            """
        )
        macro_theses = cur.fetchall()

    snapshots_dir = PROJECT_ROOT / "vault" / "macro" / "snapshots"
    snapshots = sorted(
        (p.name for p in snapshots_dir.glob("*.md") if not p.name.startswith(".")),
        reverse=True,
    )[:8]

    return templates.TemplateResponse(
        request, "macro.html",
        {
            "request": request,
            "today": date.today().isoformat(),
            "themes": themes_view,
            "macro_theses": macro_theses,
            "snapshots": snapshots,
        },
    )
