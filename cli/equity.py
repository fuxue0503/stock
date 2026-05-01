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


@app.command("index")
def index_cmd(
    ticker: str = typer.Option(..., "--ticker", "-t"),
    forms: str = typer.Option("10-K,10-Q", "--forms", help="逗号分隔的 form 类型"),
    limit: int = typer.Option(4, "--limit", "-n", help="抓最近 N 个"),
) -> None:
    """抓 filings 全文 → chunk → embed (bge-m3) → Qdrant."""
    from retrieval.indexing import index_filings_for_ticker

    form_list = [f.strip() for f in forms.split(",") if f.strip()]
    summary = index_filings_for_ticker(ticker.upper(), forms=form_list, limit=limit)
    console.print(summary)


@app.command("ask")
def ask_cmd(
    query: str = typer.Argument(..., help="自然语言问题"),
    ticker: str = typer.Option("", "--ticker", "-t", help="可选 ticker filter"),
    source_types: str = typer.Option("", "--source", "-s", help="如 '10-Q,10-K'"),
    top_k: int = typer.Option(8, "--top-k", "-k"),
    out: str = typer.Option("", "--out", "-o", help="prompt 文件路径; 默认输出到 vault/.rag_queries/"),
) -> None:
    """检索 chunks → 生成 prompt 文件供 Claude Code 接力."""
    from datetime import datetime

    from retrieval.rag import retrieve, write_prompt_file
    from storage.settings import PROJECT_ROOT

    tickers = [t.strip().upper() for t in ticker.split(",") if t.strip()] or None
    sources = [s.strip() for s in source_types.split(",") if s.strip()] or None
    hits = retrieve(query, ticker=tickers, source_types=sources, top_k=top_k)

    if not hits:
        console.print("[yellow]no hits — index more filings first?[/yellow]")
        return

    if out:
        out_path = PROJECT_ROOT / out if not out.startswith("/") else __import__("pathlib").Path(out)
    else:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = "".join(c if c.isalnum() else "_" for c in query[:40]).strip("_")
        out_path = PROJECT_ROOT / "vault" / ".rag_queries" / f"{ts}_{slug}.md"

    write_prompt_file(query, hits, out_path)
    console.print(f"[green]✓ {len(hits)} chunks → {out_path}[/green]")
    console.print(
        f"\n[cyan]Now in Claude Code, say:[/cyan]\n  Process @{out_path.relative_to(PROJECT_ROOT)}"
    )


@app.command("new-company")
def new_company_cmd(
    ticker: str = typer.Option(..., "--ticker", "-t"),
    template: str = typer.Option("", "--template", help="ai_hardware/utility 等; 缺省按 universe.yaml 推断"),
) -> None:
    """启动一家新公司覆盖: 收集数据 + 检索 chunks → 生成 brief input prompt 文件."""
    from generation.brief_generator import scaffold_brief

    out = scaffold_brief(ticker.upper(), template=template or None)
    console.print(out)


if __name__ == "__main__":
    app()
