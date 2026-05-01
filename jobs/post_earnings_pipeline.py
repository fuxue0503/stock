"""财报后端到端流程编排 — PRD §8.6 + §11.1 验证标准 6.

模拟 NVDA 财报当天 21:00 cron 触发, 跑全套:
1. EDGAR ingest (拉新 10-Q + 8-K)
2. Filings text + Qdrant index (新 filing 入向量库)
3. 跨公司对比 (生成 quarterly update note)
4. Thesis check prompt 生成 (公司层 + 关联宏观)
5. Consensus prompt 生成 (拉外部 30d 新观点)
6. 在 events 表写一条 'earnings_processed' 记录
"""

from __future__ import annotations

from datetime import date

from rich.console import Console

console = Console()


def run(ticker: str, period: str | None = None) -> None:
    ticker = ticker.upper()
    console.print(f"[bold cyan]── Post-earnings pipeline: {ticker} ──[/bold cyan]")

    # 1. ingest
    console.print("[cyan]Step 1: ingest from EDGAR...[/cyan]")
    from ingestion.edgar.pipeline import ingest_company
    try:
        ingest_company(ticker, quarters=8)
    except Exception as e:  # noqa: BLE001
        console.print(f"  [red]✗ ingest failed: {e}[/red]")

    # 2. index 新 filings (limit=2 = 最近 2 个未 indexed 的)
    console.print("\n[cyan]Step 2: index recent filings to Qdrant...[/cyan]")
    from retrieval.indexing import index_filings_for_ticker
    try:
        index_filings_for_ticker(ticker, forms=["10-K", "10-Q"], limit=2)
    except Exception as e:  # noqa: BLE001
        console.print(f"  [red]✗ index failed: {e}[/red]")

    # 3. quarterly update note
    console.print("\n[cyan]Step 3: render quarterly update note (compare table)...[/cyan]")
    from generation.compare import run_compare
    table = run_compare(ticker, "revenue,gross_margin,operating_margin,net_margin", quarters=8)
    console.print(table)

    # 4. thesis check
    console.print(f"\n[cyan]Step 4: generate thesis-check prompt for {ticker}...[/cyan]")
    from generation.thesis_check import generate_check_prompt
    print(generate_check_prompt(ticker, period))

    # 5. consensus
    console.print(f"\n[cyan]Step 5: generate consensus prompt for {ticker}...[/cyan]")
    from generation.consensus import generate_consensus_prompt
    print(generate_consensus_prompt(ticker, 30))

    # 6. event row
    from storage.db.connection import get_conn
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO events (event_type, event_date, ticker, description, confirmed)
            VALUES ('earnings_processed', %s, %s, %s, TRUE)
            """,
            (date.today(), ticker, f"Post-earnings pipeline run for {period or 'latest period'}"),
        )

    console.print(
        f"\n[green]✓ Pipeline done.[/green] Next:\n"
        f"  1. Process @vault/theses/.review_{ticker}_*.md  (in Claude Code)\n"
        f"  2. Process @vault/analyst_notes/.consensus_{ticker}_*.md\n"
        f"  3. Run `equity apply thesis-review --file <processed file>`\n"
        f"  4. View results at http://localhost:8000/theses"
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        console.print("usage: python -m jobs.post_earnings_pipeline TICKER [PERIOD]")
        sys.exit(1)
    ticker = sys.argv[1]
    period = sys.argv[2] if len(sys.argv) > 2 else None
    run(ticker, period)
