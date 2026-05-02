"""FastAPI Dashboard — 本地浏览器访问 http://localhost:8000

PRD §9 规定 4 页 (Today / Watchlist / Sectors / Macro / Theses / Filings / Analysts / Search).
MVP 阶段先做 5 页: Today / Watchlist / Filings / Macro / Theses.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from dashboard.routers import companies, filings, macro, sectors, theses, today, watchlist
from storage.settings import PROJECT_ROOT


app = FastAPI(title="Equity Research Dashboard", docs_url="/api/docs")

app.mount(
    "/static",
    StaticFiles(directory=str(PROJECT_ROOT / "dashboard" / "static")),
    name="static",
)

app.include_router(today.router)
app.include_router(watchlist.router)
app.include_router(companies.router)
app.include_router(sectors.router)
app.include_router(filings.router)
app.include_router(macro.router)
app.include_router(theses.router)


@app.get("/healthz", response_class=HTMLResponse)
def healthz() -> str:
    return "ok"
