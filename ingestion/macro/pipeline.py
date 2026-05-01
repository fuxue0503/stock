"""宏观 ingest pipeline — series_id → macro_observations 表."""

from __future__ import annotations

from pathlib import Path

import yaml
from rich.console import Console

from ingestion.macro.eia import EiaClient
from ingestion.macro.fred import FredClient
from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def _upsert_series(series_id: str, name: str, source: str, frequency: str, unit: str = "") -> None:
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO macro_series (series_id, series_name, source, frequency, unit, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (series_id) DO UPDATE SET
                series_name = EXCLUDED.series_name,
                source = EXCLUDED.source,
                frequency = EXCLUDED.frequency,
                unit = EXCLUDED.unit
            """,
            (series_id, name, source, frequency, unit, ""),
        )


def _upsert_observations(series_id: str, observations) -> int:
    n = 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for obs in observations:
            obs_date = obs.obs_date
            # EIA monthly 返回 "YYYY-MM" 形式, 补成月底
            if len(obs_date) == 7:
                obs_date = f"{obs_date}-01"
            cur.execute(
                """
                INSERT INTO macro_observations (series_id, obs_date, obs_value)
                VALUES (%s, %s, %s)
                ON CONFLICT (series_id, obs_date) DO UPDATE SET
                    obs_value = EXCLUDED.obs_value
                """,
                (series_id, obs_date, obs.obs_value),
            )
            n += 1
    return n


def pull_one_series(qualified_id: str, *, name: str | None = None, frequency: str = "") -> int:
    """qualified_id 形式: 'FRED:DGS10' / 'EIA:NG.RNGWHHD.D'."""
    if ":" not in qualified_id:
        raise ValueError(f"series id must be 'FRED:xxx' or 'EIA:xxx', got {qualified_id!r}")
    source, sid = qualified_id.split(":", 1)
    source = source.upper()

    console.print(f"[cyan]→ pulling {qualified_id}...[/cyan]")
    if source == "FRED":
        with FredClient() as c:
            meta = c.series_meta(sid)
            mname = name or meta.get("seriess", [{}])[0].get("title", sid)
            mfreq = frequency or meta.get("seriess", [{}])[0].get("frequency_short", "")
            unit = meta.get("seriess", [{}])[0].get("units_short", "")
            obs = c.observations(sid)
        _upsert_series(qualified_id, mname, "FRED", mfreq, unit)
    elif source == "EIA":
        with EiaClient() as c:
            obs = c.observations(sid)
        _upsert_series(qualified_id, name or sid, "EIA", frequency or "", "")
    elif source == "CUSTOM":
        console.print(f"[yellow]CUSTOM series {qualified_id} 由 jobs/ 单独脚本生成, skip[/yellow]")
        return 0
    else:
        raise ValueError(f"unknown source {source!r}")

    n = _upsert_observations(qualified_id, obs)
    console.print(f"  [green]✓ {n} observations[/green]")
    return n


def pull_series_batch(ids: list[str]) -> None:
    total = 0
    for sid in ids:
        try:
            total += pull_one_series(sid)
        except Exception as e:  # noqa: BLE001
            console.print(f"  [red]✗ {sid}: {e}[/red]")
    console.print(f"\n[green]done — {total} observations across {len(ids)} series[/green]")


def pull_all_configured() -> None:
    cfg_path = PROJECT_ROOT / "config" / "macro_indicators.yaml"
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    ids: list[str] = []
    for theme, series in cfg.get("themes", {}).items():
        for s in series:
            ids.append(s["id"])
    pull_series_batch(ids)
