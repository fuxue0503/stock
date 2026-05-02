"""聚合 hyperscaler 季度 capex 加总, 写入 macro_observations.

PRD §8.7 定义的 CUSTOM:hyperscaler_capex = MSFT + GOOGL + META + AMZN 季度 capex.
是宏观 thesis ai_capex_super_cycle 的核心追踪指标.

每次任一家公司新财报入库后, jobs/post_earnings_pipeline.py 会调一次本脚本.
也可以手动跑: uv run python -m jobs.aggregate_hyperscaler_capex
"""

from __future__ import annotations

from rich.console import Console

from storage.db.connection import get_conn

console = Console()

HYPERSCALERS = ["MSFT", "GOOGL", "META", "AMZN"]


def aggregate_and_store() -> int:
    sid = "CUSTOM:hyperscaler_capex"

    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO macro_series (series_id, series_name, source, frequency, unit, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (series_id) DO UPDATE SET series_name = EXCLUDED.series_name
            """,
            (
                sid,
                "Hyperscaler aggregated capex (MSFT+GOOGL+META+AMZN)",
                "CUSTOM",
                "Q",
                "USD",
                "PRD §8.7 自定义指标; 任一家公司财报后 post_earnings_pipeline 触发更新",
            ),
        )

    n = 0
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT fiscal_period,
                   COUNT(DISTINCT ticker) AS n_companies,
                   SUM(capex)              AS total_capex,
                   MIN(period_end_date)    AS earliest_end
            FROM financials_quarterly
            WHERE ticker = ANY(%s)
              AND capex IS NOT NULL
            GROUP BY fiscal_period
            HAVING COUNT(DISTINCT ticker) = %s
            ORDER BY fiscal_period
            """,
            (HYPERSCALERS, len(HYPERSCALERS)),
        )
        rows = list(cur.fetchall())

    if not rows:
        console.print(
            f"[yellow]hyperscaler_capex: 0 quarters with all 4 companies — "
            f"need to ingest MSFT/GOOGL/META/AMZN first[/yellow]"
        )
        return 0

    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for r in rows:
            obs_date = r["earliest_end"]
            cur.execute(
                """
                INSERT INTO macro_observations (series_id, obs_date, obs_value)
                VALUES (%s, %s, %s)
                ON CONFLICT (series_id, obs_date) DO UPDATE SET obs_value = EXCLUDED.obs_value
                """,
                (sid, obs_date, float(r["total_capex"])),
            )
            n += 1
            console.print(
                f"  {r['fiscal_period']} ({obs_date}): "
                f"${float(r['total_capex'])/1e9:,.1f}B"
            )
    console.print(f"[green]✓ {n} quarters aggregated into {sid}[/green]")
    return n


if __name__ == "__main__":
    aggregate_and_store()
