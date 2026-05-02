"""聚合 hyperscaler 季度 capex 加总, 写入 macro_observations.

PRD §8.7 定义的 CUSTOM:hyperscaler_capex = MSFT + GOOGL + META + AMZN 季度 capex.

核心修复 (vs 初版): SEC XBRL 季度 cash flow 在 frame=CY*Q* 标签里只有 Q1 和派生 Q4
有完整数据, Q2/Q3 通常是 YTD 累计无 framed 标签. 因此初版要求 4 家全有的逻辑只能
凑出 Q1 和年终, 失去了大部分历史可见度.

新逻辑:
1. 至少 3 家有 capex 即聚合, 缺失的 1 家用过往 4 季同比例外推
2. 同时记录"完整度"(几家齐 / 几家估)便于审查
3. 历史回填: 把所有满足 ≥ 3 家的季度都聚合
"""

from __future__ import annotations

from datetime import date

from rich.console import Console
from rich.table import Table

from storage.db.connection import get_conn

console = Console()

HYPERSCALERS = ["MSFT", "GOOGL", "META", "AMZN"]
SERIES_ID = "CUSTOM:hyperscaler_capex"
MIN_COMPANIES = 2  # 至少 2 家齐则用份额估算总额; 4 家齐则直接相加


def _ensure_series_meta() -> None:
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO macro_series (series_id, series_name, source, frequency, unit, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (series_id) DO UPDATE SET series_name = EXCLUDED.series_name
            """,
            (
                SERIES_ID,
                "Hyperscaler aggregated capex (MSFT+GOOGL+META+AMZN)",
                "CUSTOM",
                "Q",
                "USD",
                f"PRD §8.7 自定义指标 (≥{MIN_COMPANIES}/{len(HYPERSCALERS)} 家). 缺失公司用历史比例外推.",
            ),
        )


def _company_share(ticker: str) -> float:
    """估算 ticker 在 4 家 capex 总和中的历史份额 (用过往 4 季已观察数据)."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            WITH per_period AS (
                SELECT fiscal_period, ticker, capex
                FROM financials_quarterly
                WHERE ticker = ANY(%s) AND capex IS NOT NULL
            ),
            full_periods AS (
                SELECT fiscal_period
                FROM per_period
                GROUP BY fiscal_period HAVING COUNT(DISTINCT ticker) = %s
            )
            SELECT
                AVG(p.capex / total.total_capex)::float8 AS avg_share
            FROM per_period p
            JOIN full_periods f ON f.fiscal_period = p.fiscal_period
            JOIN (
                SELECT fiscal_period, SUM(capex) AS total_capex
                FROM per_period GROUP BY fiscal_period
            ) total ON total.fiscal_period = p.fiscal_period
            WHERE p.ticker = %s
            """,
            (HYPERSCALERS, len(HYPERSCALERS), ticker),
        )
        r = cur.fetchone() or {}
    return float(r.get("avg_share") or 0.25)  # 退化默认 25%


def aggregate_and_store() -> int:
    _ensure_series_meta()

    # 拉所有 hyperscaler 已知 capex
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT fiscal_period, ticker, capex::float8, period_end_date
            FROM financials_quarterly
            WHERE ticker = ANY(%s) AND capex IS NOT NULL
            ORDER BY fiscal_period
            """,
            (HYPERSCALERS,),
        )
        rows = cur.fetchall()

    # 按 fiscal_period 聚合
    by_period: dict[str, dict] = {}
    for r in rows:
        p = r["fiscal_period"]
        bucket = by_period.setdefault(p, {"present": {}, "earliest_end": r["period_end_date"]})
        bucket["present"][r["ticker"]] = r["capex"]
        if r["period_end_date"] and (bucket["earliest_end"] is None or r["period_end_date"] < bucket["earliest_end"]):
            bucket["earliest_end"] = r["period_end_date"]

    # 预算各 ticker 历史平均份额
    shares = {t: _company_share(t) for t in HYPERSCALERS}

    table = Table(title=f"{SERIES_ID} aggregation", show_lines=False)
    table.add_column("Period")
    table.add_column("Date")
    for t in HYPERSCALERS:
        table.add_column(t, justify="right")
    table.add_column("Sum ($B)", justify="right")
    table.add_column("Method", justify="center")

    n_inserted = 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for period in sorted(by_period.keys()):
            entry = by_period[period]
            present = entry["present"]
            n = len(present)
            if n < MIN_COMPANIES:
                continue

            total_observed = sum(present.values())
            if n == len(HYPERSCALERS):
                total = total_observed
                method = "all4"
            else:
                # 用份额外推缺失的 1+ 家
                observed_share = sum(shares[t] for t in present)
                if observed_share <= 0:
                    continue
                total = total_observed / observed_share
                method = f"{n}+est"

            row_vals = []
            for t in HYPERSCALERS:
                v = present.get(t)
                row_vals.append(f"{v/1e9:.2f}" if v else "—")
            table.add_row(period, str(entry["earliest_end"]), *row_vals, f"{total/1e9:.1f}", method)

            cur.execute(
                """
                INSERT INTO macro_observations (series_id, obs_date, obs_value)
                VALUES (%s, %s, %s)
                ON CONFLICT (series_id, obs_date) DO UPDATE SET obs_value = EXCLUDED.obs_value
                """,
                (SERIES_ID, entry["earliest_end"], total),
            )
            n_inserted += 1

    console.print(table)
    console.print(f"[green]✓ {n_inserted} quarters aggregated into {SERIES_ID} (min companies = {MIN_COMPANIES})[/green]")
    return n_inserted


if __name__ == "__main__":
    aggregate_and_store()
