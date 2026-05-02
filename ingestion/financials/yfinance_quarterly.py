"""yfinance 季度财务兜底 — 给 IFRS 外国发行人 (TSM/ASML 等) 用.

注: yfinance 数据没有 SEC 那么权威, 但对外国发行人是唯一免费可拿的季度数字.
入库时 source='yfinance', 后续如有更好数据源会被覆盖.
"""

from __future__ import annotations

import json
from datetime import date

import pandas as pd
import yfinance as yf
from rich.console import Console

from storage.db.connection import get_conn

console = Console()


def _to_calendar_period(d) -> str:
    if pd.isna(d):
        return ""
    if isinstance(d, str):
        d = pd.to_datetime(d)
    q = (d.month - 1) // 3 + 1
    return f"CY{d.year}Q{q}"


def ingest_yfinance_quarterly(ticker: str, quarters: int = 8) -> int:
    """从 yfinance 拉季度损益 + 现金流, 写入 financials_quarterly (source='yfinance')."""
    t = yf.Ticker(ticker.upper())
    inc = t.quarterly_financials  # DataFrame: rows = items, cols = period_end dates
    cf = t.quarterly_cashflow

    if inc is None or inc.empty:
        console.print(f"[yellow]yfinance: no quarterly financials for {ticker}[/yellow]")
        return 0

    # Available items vary by company; check which present
    def _row(df, names):
        for n in names:
            if n in df.index:
                return df.loc[n]
        return None

    rev = _row(inc, ["Total Revenue", "TotalRevenue", "Revenue"])
    gp = _row(inc, ["Gross Profit", "GrossProfit"])
    op = _row(inc, ["Operating Income", "OperatingIncome"])
    ni = _row(inc, ["Net Income", "NetIncome", "Net Income Common Stockholders"])
    ocf = _row(cf, ["Operating Cash Flow", "OperatingCashFlow", "Total Cash From Operating Activities"]) if cf is not None and not cf.empty else None
    capex = _row(cf, ["Capital Expenditure", "CapitalExpenditure", "CapitalExpenditures"]) if cf is not None and not cf.empty else None

    n = 0
    cols_seen = list(inc.columns)[:quarters]
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for col in cols_seen:
            period = _to_calendar_period(col)
            if not period:
                continue
            period_end = pd.Timestamp(col).date().isoformat()
            cap_v = float(capex[col]) if capex is not None and col in capex.index else None
            ocf_v = float(ocf[col]) if ocf is not None and col in ocf.index else None
            fcf_v = (ocf_v - abs(cap_v)) if (ocf_v is not None and cap_v is not None) else None
            cur.execute(
                """
                INSERT INTO financials_quarterly (
                    ticker, fiscal_period, period_end_date, filing_date,
                    revenue, gross_profit, operating_income, net_income,
                    free_cash_flow, capex, raw_json, source, inserted_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (ticker, fiscal_period) DO NOTHING
                """,
                (
                    ticker.upper(), period, period_end, None,
                    float(rev[col]) if rev is not None and col in rev.index else None,
                    float(gp[col])  if gp  is not None and col in gp.index  else None,
                    float(op[col])  if op  is not None and col in op.index  else None,
                    float(ni[col])  if ni  is not None and col in ni.index  else None,
                    fcf_v,
                    abs(cap_v) if cap_v is not None else None,  # capex 在 cash flow 里通常是负的, 取绝对值
                    json.dumps({"source_note": "yfinance fallback for foreign filer"}),
                    "yfinance",
                ),
            )
            if cur.rowcount:
                n += 1
    console.print(f"[green]✓ {ticker}: {n} quarters via yfinance fallback[/green]")
    return n
