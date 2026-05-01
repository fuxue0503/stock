"""跨公司 / 跨期对比 — equity compare 后端.

用法:
  equity compare NVDA --metric revenue,gross_margin --quarters 8
  equity compare NVDA,AMD,AVGO --metric revenue --quarters 4
"""

from __future__ import annotations

from dataclasses import dataclass

from rich.console import Console
from rich.table import Table

from storage.db.connection import get_conn

console = Console()

# 派生指标 — 从 financials_quarterly 列计算
DERIVED = {
    "gross_margin": lambda r: (
        float(r["gross_profit"]) / float(r["revenue"])
        if r["gross_profit"] and r["revenue"]
        else None
    ),
    "operating_margin": lambda r: (
        float(r["operating_income"]) / float(r["revenue"])
        if r["operating_income"] and r["revenue"]
        else None
    ),
    "net_margin": lambda r: (
        float(r["net_income"]) / float(r["revenue"])
        if r["net_income"] and r["revenue"]
        else None
    ),
}

RAW_METRICS = {"revenue", "gross_profit", "operating_income", "net_income", "capex", "free_cash_flow"}
ALL_METRICS = RAW_METRICS | set(DERIVED.keys())


@dataclass(slots=True)
class Cell:
    ticker: str
    fiscal_period: str
    metric: str
    value: float | None


def fetch_metrics(tickers: list[str], metrics: list[str], quarters: int) -> list[Cell]:
    cols_needed = set()
    for m in metrics:
        if m in DERIVED:
            cols_needed |= {"revenue", "gross_profit", "operating_income", "net_income"}
        elif m in RAW_METRICS:
            cols_needed.add(m)
    cols_needed |= {"revenue", "gross_profit", "operating_income", "net_income", "capex", "free_cash_flow"}
    col_list = ", ".join(sorted(cols_needed))

    placeholders = ",".join(["%s"] * len(tickers))
    sql = f"""
        SELECT ticker, fiscal_period, {col_list}
        FROM financials_quarterly
        WHERE ticker IN ({placeholders})
        ORDER BY ticker, fiscal_period DESC
    """
    cells: list[Cell] = []
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, tickers)
        rows_by_ticker: dict[str, list[dict]] = {}
        for r in cur.fetchall():
            rows_by_ticker.setdefault(r["ticker"], []).append(r)

    for ticker in tickers:
        rows = rows_by_ticker.get(ticker, [])[:quarters]
        for r in rows:
            for m in metrics:
                if m in DERIVED:
                    val = DERIVED[m](r)
                elif m in RAW_METRICS:
                    val = float(r[m]) if r[m] is not None else None
                else:
                    raise ValueError(f"unknown metric {m!r}; valid: {sorted(ALL_METRICS)}")
                cells.append(
                    Cell(ticker=ticker, fiscal_period=r["fiscal_period"], metric=m, value=val)
                )
    return cells


def fmt_value(metric: str, val: float | None) -> str:
    if val is None:
        return "—"
    if metric in {"revenue", "gross_profit", "operating_income", "net_income", "capex", "free_cash_flow"}:
        return f"{val/1e9:,.2f}B"
    if metric.endswith("_margin"):
        return f"{val*100:,.1f}%"
    return f"{val:,.2f}"


def render_table(cells: list[Cell], tickers: list[str], metrics: list[str]) -> Table:
    """One row per fiscal_period, columns = ticker × metric."""
    periods = sorted({c.fiscal_period for c in cells}, reverse=True)
    title = f"compare — tickers: {','.join(tickers)} · metrics: {','.join(metrics)}"
    table = Table(title=title, show_lines=False)
    table.add_column("Period", style="bold")
    for t in tickers:
        for m in metrics:
            table.add_column(f"{t} · {m}", justify="right")

    cell_map = {(c.ticker, c.fiscal_period, c.metric): c.value for c in cells}
    for p in periods:
        row = [p]
        for t in tickers:
            for m in metrics:
                row.append(fmt_value(m, cell_map.get((t, p, m))))
        table.add_row(*row)
    return table


def run_compare(tickers_csv: str, metrics_csv: str, quarters: int = 8) -> Table:
    tickers = [t.strip().upper() for t in tickers_csv.split(",") if t.strip()]
    metrics = [m.strip() for m in metrics_csv.split(",") if m.strip()]
    cells = fetch_metrics(tickers, metrics, quarters)
    return render_table(cells, tickers, metrics)
