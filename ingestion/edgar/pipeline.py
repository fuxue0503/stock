"""EDGAR ingest pipeline — ticker → companies/filings/financials_quarterly 三表."""

from __future__ import annotations

import json
from typing import Any

from rich.console import Console
from rich.table import Table

from ingestion.edgar.client import EdgarClient
from ingestion.edgar.xbrl import QuarterlyFact, extract_quarterly
from storage.db.connection import get_conn

console = Console()


def _upsert_company(cik: str, ticker: str, name: str) -> None:
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO companies (ticker, cik, name, updated_at)
            VALUES (%s, %s, %s, NOW())
            ON CONFLICT (ticker) DO UPDATE
            SET cik = EXCLUDED.cik,
                name = EXCLUDED.name,
                updated_at = NOW()
            """,
            (ticker, cik, name),
        )


def _upsert_financials(ticker: str, facts: list[QuarterlyFact]) -> int:
    inserted = 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for f in facts:
            cur.execute(
                """
                INSERT INTO financials_quarterly (
                    ticker, fiscal_period, period_end_date, filing_date,
                    revenue, gross_profit, operating_income, net_income,
                    free_cash_flow, capex, raw_json, source, inserted_at
                ) VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, NOW()
                )
                ON CONFLICT (ticker, fiscal_period) DO UPDATE SET
                    period_end_date = EXCLUDED.period_end_date,
                    filing_date     = EXCLUDED.filing_date,
                    revenue         = EXCLUDED.revenue,
                    gross_profit    = EXCLUDED.gross_profit,
                    operating_income= EXCLUDED.operating_income,
                    net_income      = EXCLUDED.net_income,
                    free_cash_flow  = EXCLUDED.free_cash_flow,
                    capex           = EXCLUDED.capex,
                    raw_json        = EXCLUDED.raw_json,
                    source          = EXCLUDED.source,
                    inserted_at     = NOW()
                """,
                (
                    ticker,
                    f.fiscal_period,
                    f.period_end_date or None,
                    f.filing_date or None,
                    f.revenue,
                    f.gross_profit,
                    f.operating_income,
                    f.net_income,
                    f.free_cash_flow,
                    f.capex,
                    json.dumps(
                        {
                            "form": f.form,
                            "operating_cash_flow": f.operating_cash_flow,
                        }
                    ),
                    "edgar_xbrl",
                ),
            )
            inserted += 1
    return inserted


def _upsert_filings(ticker: str, submissions: dict[str, Any], cik: str, limit: int) -> int:
    """从 submissions.recent 拉最近 N 条 10-K/10-Q/8-K 元数据入 filings 表."""
    recent = submissions.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    accessions = recent.get("accessionNumber", [])
    filing_dates = recent.get("filingDate", [])
    report_dates = recent.get("reportDate", [])
    primary_docs = recent.get("primaryDocument", [])

    inserted = 0
    cik_int = str(int(cik))
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for form, acc, fdate, rdate, pdoc in zip(
            forms, accessions, filing_dates, report_dates, primary_docs, strict=False
        ):
            if form not in {"10-K", "10-Q", "8-K", "DEF 14A", "20-F", "6-K"}:
                continue
            acc_clean = acc.replace("-", "")
            url = (
                f"https://www.sec.gov/Archives/edgar/data/"
                f"{cik_int}/{acc_clean}/{pdoc}"
            )
            filing_id = f"{ticker}_{form}_{acc}"
            cur.execute(
                """
                INSERT INTO filings (
                    filing_id, ticker, form_type, filing_date, period_of_report, url
                ) VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (filing_id) DO NOTHING
                """,
                (filing_id, ticker, form, fdate or None, rdate or None, url),
            )
            inserted += 1
            if inserted >= limit:
                break
    return inserted


def ingest_company(ticker: str, *, quarters: int = 8, filings_limit: int = 40) -> Table:
    """端到端: ticker → CIK → submissions + company_facts → DB 三表."""
    ticker = ticker.upper()
    with EdgarClient() as edgar:
        console.print(f"[cyan]→ Looking up CIK for {ticker}...[/cyan]")
        cik = edgar.lookup_cik(ticker)
        console.print(f"  CIK={cik}")

        console.print(f"[cyan]→ Fetching submissions metadata...[/cyan]")
        subs = edgar.submissions(cik)
        name = subs.get("name", ticker)
        _upsert_company(cik, ticker, name)

        console.print(f"[cyan]→ Inserting filings metadata...[/cyan]")
        filings_n = _upsert_filings(ticker, subs, cik, limit=filings_limit)

        console.print(f"[cyan]→ Fetching XBRL company facts...[/cyan]")
        facts_json = edgar.company_facts(cik)
        all_facts = extract_quarterly(facts_json)
        recent_facts = sorted(all_facts, key=lambda f: f.period_end_date)[-quarters:]
        fin_n = _upsert_financials(ticker, recent_facts)

    table = Table(title=f"Ingested {ticker} ({name})")
    table.add_column("Stage")
    table.add_column("Count", justify="right")
    table.add_row("filings inserted/updated", str(filings_n))
    table.add_row("financials_quarterly rows", str(fin_n))
    table.add_row("most recent period", recent_facts[-1].fiscal_period if recent_facts else "—")
    return table
