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


@app.command("compare")
def compare_cmd(
    tickers: str = typer.Argument(..., help="逗号分隔的 tickers, 如 NVDA,AMD,AVGO"),
    metric: str = typer.Option(
        "revenue,gross_margin,operating_margin,net_margin",
        "--metric", "-m",
        help="逗号分隔; 支持 revenue/gross_profit/operating_income/net_income/capex/free_cash_flow + gross_margin/operating_margin/net_margin",
    ),
    quarters: int = typer.Option(8, "--quarters", "-q"),
) -> None:
    """跨公司 / 跨期对比表."""
    from generation.compare import run_compare

    table = run_compare(tickers, metric, quarters)
    console.print(table)


@app.command("thesis")
def thesis_cmd(
    action: str = typer.Argument(..., help="add | add-macro | list"),
    yaml_file: str = typer.Option("", "--from", help="add/add-macro 的 YAML 输入文件路径"),
) -> None:
    """thesis CRUD: equity thesis add --from path/to/thesis.yaml ; equity thesis list."""
    from pathlib import Path

    from generation.thesis_crud import add_company_thesis, add_macro_thesis, list_all

    if action == "list":
        console.print(list_all())
        return
    if not yaml_file:
        console.print("[red]--from path/to/thesis.yaml is required for add[/red]")
        raise typer.Exit(1)
    p = Path(yaml_file)
    if action == "add":
        tid = add_company_thesis(p)
        console.print(f"[green]✓ company thesis added (thesis_id={tid})[/green]")
    elif action == "add-macro":
        mid = add_macro_thesis(p)
        console.print(f"[green]✓ macro thesis added (macro_thesis_id={mid})[/green]")
    else:
        console.print(f"[red]unknown action {action!r}; use add | add-macro | list[/red]")
        raise typer.Exit(1)


@app.command("dashboard")
def dashboard_cmd(
    host: str = typer.Option("127.0.0.1", "--host"),
    port: int = typer.Option(8000, "--port"),
    reload: bool = typer.Option(False, "--reload"),
) -> None:
    """启动 FastAPI Dashboard (本地浏览器访问 http://localhost:8000)."""
    import uvicorn

    uvicorn.run("dashboard.main:app", host=host, port=port, reload=reload)


@app.command("macro-snapshot")
def macro_snapshot_cmd(
    week: str = typer.Option("", "--week", help="如 '2026-W18'; 缺省用本周"),
) -> None:
    """生成本周宏观快照 prompt 文件 (Claude Code 接力填充)."""
    from generation.macro_snapshot import generate_snapshot_prompt

    out = generate_snapshot_prompt(week or None)
    console.print(out)


@app.command("thesis-check")
def thesis_check_cmd(
    ticker: str = typer.Option("", "--ticker", help="公司层 thesis 检查; 留空则检查全部宏观 thesis"),
    period: str = typer.Option("", "--period", help="如 CY2025Q3"),
) -> None:
    """生成 thesis 验证 prompt 文件."""
    from generation.thesis_check import generate_check_prompt

    out = generate_check_prompt(ticker or None, period or None)
    console.print(out)


@app.command("analyst-pull")
def analyst_pull_cmd() -> None:
    """从 config/analyst_sources.yaml 配置的 RSS 源拉新文章入 analyst_notes 表."""
    from ingestion.analyst.rss_puller import pull_all_sources

    pull_all_sources()


@app.command("analyst-process")
def analyst_process_cmd(
    limit: int = typer.Option(20, "--limit", "-n"),
) -> None:
    """生成"待摘要"的 prompt 文件: 把 analyst_notes 里 summary IS NULL 的文章合并供 Claude Code 接力."""
    from ingestion.analyst.process_queue import generate_queue_prompt

    out = generate_queue_prompt(limit)
    console.print(out)


@app.command("news-pull")
def news_pull_cmd(
    ticker: str = typer.Option("", "--ticker", "-t", help="单个 ticker; 留空则拉所有 companies"),
    limit: int = typer.Option(15, "--limit", "-n"),
) -> None:
    """从 yfinance 拉新闻 → news 表 (按 url 去重 + 优先级打分)."""
    from ingestion.news.yfinance_news import pull_all_companies, pull_for_ticker

    if ticker:
        n = pull_for_ticker(ticker.upper(), limit=limit)
        console.print(f"[green]✓ {ticker}: {n} new news rows[/green]")
    else:
        pull_all_companies()


@app.command("news-rescore")
def news_rescore_cmd() -> None:
    """重算所有 news 的 priority_score (scoring 算法升级后批量回填)."""
    from ingestion.news.yfinance_news import rescore_all

    n = rescore_all()
    console.print(f"[green]✓ rescored {n} news rows[/green]")


@app.command("apply")
def apply_cmd(
    kind: str = typer.Argument(..., help="thesis-review | analyst-updates"),
    file: str = typer.Option(..., "--file", "-f", help="处理过的 markdown 文件 (含 yaml 块)"),
) -> None:
    """把 Claude Code 处理过的 prompt 文件里的 YAML 块写回 DB."""
    from pathlib import Path
    from generation.apply_handlers import apply_analyst_updates, apply_thesis_review

    p = Path(file)
    if not p.exists():
        console.print(f"[red]file not found: {p}[/red]")
        raise typer.Exit(1)
    if kind == "thesis-review":
        apply_thesis_review(p)
    elif kind == "analyst-updates":
        apply_analyst_updates(p)
    else:
        console.print(f"[red]unknown kind {kind!r}; use thesis-review | analyst-updates[/red]")
        raise typer.Exit(1)


@app.command("consensus")
def consensus_cmd(
    ticker: str = typer.Option(..., "--ticker", "-t"),
    window_days: int = typer.Option(30, "--window", "-d"),
) -> None:
    """生成 consensus prompt — 把指定 ticker 最近 N 天的外部观点聚合."""
    from generation.consensus import generate_consensus_prompt

    out = generate_consensus_prompt(ticker.upper(), window_days)
    console.print(out)


if __name__ == "__main__":
    app()
