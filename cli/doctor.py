"""equity doctor — 环境健康度检查."""

from __future__ import annotations

import socket

import httpx
from rich.console import Console
from rich.table import Table

from storage.settings import get_settings

console = Console()


def _check_tcp(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run_doctor() -> None:
    s = get_settings()
    table = Table(title="equity doctor", show_lines=False)
    table.add_column("Check")
    table.add_column("Status")
    table.add_column("Detail")

    keys = [
        ("ANTHROPIC_API_KEY", s.anthropic_api_key, True),
        ("FRED_API_KEY", s.fred_api_key, True),
        ("EIA_API_KEY", s.eia_api_key, True),
        ("SEC_USER_AGENT", s.sec_user_agent, True),
        ("FMP_API_KEY", s.fmp_api_key, False),
        ("ALPHA_VANTAGE_API_KEY", s.alpha_vantage_api_key, False),
        ("NEWSAPI_KEY", s.newsapi_key, False),
    ]
    for name, val, required in keys:
        if val and val != "REPLACE_ME" and not val.endswith("REPLACE_ME"):
            status = "[green]✓[/green]"
            detail = f"len={len(val)}"
        else:
            status = "[red]✗[/red]" if required else "[yellow]–[/yellow]"
            detail = "missing (required)" if required else "missing (optional)"
        table.add_row(name, status, detail)

    pg_up = _check_tcp(s.postgres_host, s.postgres_port)
    table.add_row(
        f"Postgres @ {s.postgres_host}:{s.postgres_port}",
        "[green]✓[/green]" if pg_up else "[red]✗[/red]",
        "tcp ok" if pg_up else "down — run `docker compose up -d`",
    )

    qd_up = _check_tcp(s.qdrant_host, s.qdrant_port)
    table.add_row(
        f"Qdrant @ {s.qdrant_host}:{s.qdrant_port}",
        "[green]✓[/green]" if qd_up else "[red]✗[/red]",
        "tcp ok" if qd_up else "down — run `docker compose up -d`",
    )

    if s.fred_api_key:
        try:
            r = httpx.get(
                "https://api.stlouisfed.org/fred/series/observations",
                params={
                    "series_id": "DGS10",
                    "api_key": s.fred_api_key,
                    "file_type": "json",
                    "limit": 1,
                },
                timeout=5.0,
            )
            ok = r.status_code == 200
            table.add_row(
                "FRED API ping", "[green]✓[/green]" if ok else "[red]✗[/red]", f"http {r.status_code}"
            )
        except Exception as e:  # noqa: BLE001
            table.add_row("FRED API ping", "[red]✗[/red]", str(e)[:80])

    console.print(table)
