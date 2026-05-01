"""Thesis check prompt 生成器 — PRD §8.5.

用法:
  uv run equity thesis-check --ticker NVDA --period CY2025Q3
  → vault/theses/.review_NVDA_CY2025Q3.md

  在 Claude Code 里说: Process @vault/theses/.review_NVDA_CY2025Q3.md
  → 我读 thesis success/failure criteria + 本季财务 + 检索 transcript 引用
  → 给每条 thesis 写 verdict + 证据
  → 由用户跑 `equity thesis-check apply --file ...` 写回 thesis_reviews 表
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from rich.console import Console

from retrieval.rag import retrieve
from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def _company_theses(ticker: str) -> list[dict]:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT thesis_id, ticker, thesis_type, thesis_text,
                   success_criteria, failure_criteria, written_date, last_review_date
            FROM theses
            WHERE ticker = %s AND current_status = 'active'
            ORDER BY thesis_id
            """,
            (ticker,),
        )
        return list(cur.fetchall())


def _macro_theses() -> list[dict]:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT macro_thesis_id, title, thesis_text, related_series, related_sectors,
                   success_criteria, failure_criteria, written_date, last_review_date
            FROM macro_theses
            WHERE current_status = 'active'
            ORDER BY macro_thesis_id
            """
        )
        return list(cur.fetchall())


def _financials_md(ticker: str, period: str | None) -> str:
    with get_conn() as conn, conn.cursor() as cur:
        if period:
            cur.execute(
                """
                SELECT * FROM financials_quarterly
                WHERE ticker = %s ORDER BY fiscal_period DESC LIMIT 4
                """,
                (ticker,),
            )
        else:
            cur.execute(
                "SELECT * FROM financials_quarterly WHERE ticker = %s ORDER BY fiscal_period DESC LIMIT 4",
                (ticker,),
            )
        rows = list(cur.fetchall())
    if not rows:
        return "_(no data)_"
    out = ["| Period | Revenue | GP | OI | NI | Capex | FCF |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        def b(x):
            return f"{float(x)/1e9:,.2f}B" if x is not None else "—"
        out.append(
            f"| {r['fiscal_period']} | {b(r['revenue'])} | {b(r['gross_profit'])} | "
            f"{b(r['operating_income'])} | {b(r['net_income'])} | "
            f"{b(r['capex'])} | {b(r['free_cash_flow'])} |"
        )
    return "\n".join(out)


def _format_chunks(hits: list) -> str:
    if not hits:
        return "_(no relevant chunks found)_"
    out = []
    for i, h in enumerate(hits, 1):
        m = h.metadata
        out.append(f"#### [{i}] {m.get('source_type', '?')} · {m.get('date', '?')} · "
                   f"{m.get('section', '?')} · score={h.score:.2f}")
        out.append(f"url: {m.get('url', '')}")
        out.append("")
        out.append(h.text)
        out.append("")
    return "\n".join(out)


def generate_check_prompt(ticker: str | None, period: str | None) -> str:
    company_theses = _company_theses(ticker.upper()) if ticker else []
    macro_th = _macro_theses() if not ticker else []

    if not company_theses and not macro_th:
        return "[yellow]no active theses to check[/yellow]"

    out_dir = PROJECT_ROOT / "vault" / "theses"
    out_dir.mkdir(parents=True, exist_ok=True)
    if ticker:
        prompt_path = out_dir / f".review_{ticker.upper()}_{period or date.today().isoformat()}.md"
    else:
        prompt_path = out_dir / f".review_macro_{date.today().isoformat()}.md"

    sections: list[str] = []

    # 公司层
    for th in company_theses:
        # 检索 transcript 引用 (按 success/failure criteria 关键词)
        ticker = th["ticker"]
        # 简化: 用 thesis_text 前 80 字作为 query, 检索最近 4 季 chunks
        query = th["thesis_text"][:120]
        hits = retrieve(query, ticker=ticker, top_k=4)

        sections.append(
            f"### Company thesis #{th['thesis_id']} — {ticker} ({th['thesis_type']})\n\n"
            f"**Written**: {th['written_date']}\n"
            f"**Last review**: {th['last_review_date'] or '—'}\n\n"
            f"#### Thesis\n\n{th['thesis_text']}\n\n"
            f"#### Success criteria\n\n{th['success_criteria']}\n\n"
            f"#### Failure criteria\n\n{th['failure_criteria']}\n\n"
            f"#### Recent financials ({ticker})\n\n{_financials_md(ticker, period)}\n\n"
            f"#### Relevant filings chunks (top 4 by similarity)\n\n{_format_chunks(hits)}\n\n"
            f"---\n"
        )

    # 宏观层
    for mt in macro_th:
        sections.append(
            f"### Macro thesis #{mt['macro_thesis_id']} — {mt['title']}\n\n"
            f"**Written**: {mt['written_date']}\n"
            f"**Last review**: {mt['last_review_date'] or '—'}\n"
            f"**Related sectors**: {mt['related_sectors']}\n"
            f"**Related series**: {mt['related_series']}\n\n"
            f"#### Thesis\n\n{mt['thesis_text']}\n\n"
            f"#### Success criteria\n\n{mt['success_criteria']}\n\n"
            f"#### Failure criteria\n\n{mt['failure_criteria']}\n\n"
            f"_(macro thesis 检查不依赖 RAG, 主要看 macro_observations + financials_quarterly 派生指标_\n\n"
            f"---\n"
        )

    body = (
        f"# Thesis check prompt — "
        f"{('ticker=' + ticker.upper()) if ticker else 'all macro theses'}\n\n"
        f"> 由 `equity thesis-check` 生成 ({date.today()}).\n"
        f"> Claude Code 处理后, 应在最末追加一份 YAML verdicts 区块, 用户跑\n"
        f"> `equity thesis-check-apply --from <this file>` 写回 `thesis_reviews` 表.\n\n"
        f"## 待验证 thesis\n\n"
        f"{''.join(sections)}\n\n"
        f"## 你需要做的\n\n"
        f"对每条 thesis:\n"
        f"1. 对照 success/failure criteria, 用上面提供的财务表 + chunks (公司层) 或\n"
        f"   宏观系列状态 (宏观层) 给出 verdict: `validated` / `failed` / `mixed` / `inconclusive`.\n"
        f"2. 给一段 200 字以内的 evidence (引用具体数字 + chunks).\n"
        f"3. 在文末追加一个 YAML 块, 形如:\n\n"
        f"```yaml\n"
        f"verdicts:\n"
        f"  - thesis_id: 1               # 公司层用 thesis_id; 宏观层用 macro_thesis_id 字段\n"
        f"    fiscal_period: CY2025Q3\n"
        f"    verdict: validated\n"
        f"    evidence: |\n"
        f"      ...\n"
        f"```\n"
    )
    prompt_path.write_text(body, encoding="utf-8")

    return (
        f"[green]✓ thesis check prompt → {prompt_path.relative_to(PROJECT_ROOT)}[/green]\n"
        f"[cyan]Now in Claude Code, say:[/cyan]\n"
        f"  Process @{prompt_path.relative_to(PROJECT_ROOT)}"
    )
