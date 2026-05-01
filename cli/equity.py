"""equity CLI — 全部子命令的入口.

用法:
    uv run equity init-db
    uv run equity ingest --ticker NVDA
    uv run equity macro-pull --series FRED:DGS10
    uv run equity ask "..." --ticker NVDA
"""

from __future__ import annotations

import typer
from rich.console import Console

app = typer.Typer(
    name="equity",
    help="个人美股商业分析操作系统 CLI",
    no_args_is_help=True,
    pretty_exceptions_show_locals=False,
)
console = Console()


@app.command("init-db")
def init_db_cmd() -> None:
    """加载 storage/db/schema.sql 到 Postgres (幂等)."""
    from storage.db.connection import init_db

    console.print("[cyan]Loading schema.sql into Postgres...[/cyan]")
    init_db()
    console.print("[green]✓ schema initialized[/green]")


@app.command("ingest")
def ingest_cmd(
    ticker: str = typer.Option(..., "--ticker", "-t", help="股票代码, 如 NVDA"),
    quarters: int = typer.Option(8, "--quarters", "-q", help="拉最近 N 个季度"),
) -> None:
    """从 EDGAR 抓取 10-K/10-Q/8-K + XBRL 财务数据."""
    from ingestion.edgar.pipeline import ingest_company

    console.print(f"[cyan]Ingesting {ticker} (last {quarters} quarters)...[/cyan]")
    summary = ingest_company(ticker.upper(), quarters=quarters)
    console.print(summary)


@app.command("macro-pull")
def macro_pull_cmd(
    series: str = typer.Option(
        ...,
        "--series",
        "-s",
        help="逗号分隔的 series_id, 如 FRED:DGS10,EIA:NG.RNGWHHD.D",
    ),
) -> None:
    """从 FRED / EIA 抓取宏观时间序列."""
    from ingestion.macro.pipeline import pull_series_batch

    ids = [s.strip() for s in series.split(",") if s.strip()]
    pull_series_batch(ids)


@app.command("macro-pull-all")
def macro_pull_all_cmd() -> None:
    """按 config/macro_indicators.yaml 抓取全部已配置宏观指标."""
    from ingestion.macro.pipeline import pull_all_configured

    pull_all_configured()


@app.command("doctor")
def doctor_cmd() -> None:
    """检查环境健康度: .env, Postgres, Qdrant, API keys."""
    from cli.doctor import run_doctor

    run_doctor()


if __name__ == "__main__":
    app()
