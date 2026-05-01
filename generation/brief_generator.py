"""公司 brief 生成器 — 收集数据 + 检索 chunks → 生成 prompt 文件.

工作流:
  equity new-company --ticker NVDA
    ↓
  vault/companies/NVDA/.brief_input.md   (prompt 文件)
    ↓
  在 Claude Code 里说 "Process @vault/companies/NVDA/.brief_input.md"
    ↓
  我读取 prompt, 渲染填充模板, 写 vault/companies/NVDA.md
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from rich.console import Console

from retrieval.rag import retrieve
from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def _load_universe() -> dict:
    return yaml.safe_load(
        (PROJECT_ROOT / "config" / "universe.yaml").read_text(encoding="utf-8")
    )


def _infer_template(ticker: str) -> tuple[str, str]:
    """从 universe.yaml 推断 (template, sub_sector)."""
    u = _load_universe()
    for sub_sector, entries in (u.get("tier_1") or {}).items():
        for e in entries:
            if e["ticker"].upper() == ticker:
                return e.get("template", "ai_hardware"), sub_sector
    # T2 默认按子板块名匹配模板
    for sub_sector, tickers in (u.get("tier_2") or {}).items():
        if ticker in tickers:
            tpl = {
                "ai_hardware": "ai_hardware",
                "ai_apps": "ai_app",
                "ai_models": "ai_platform",
                "power": "utility",
            }.get(sub_sector, "ai_hardware")
            return tpl, sub_sector
    return "ai_hardware", "unknown"


def _financial_summary_md(ticker: str) -> str:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT fiscal_period, period_end_date,
                   revenue, gross_profit, operating_income, net_income,
                   capex, free_cash_flow
            FROM financials_quarterly
            WHERE ticker = %s
            ORDER BY fiscal_period DESC
            LIMIT 8
            """,
            (ticker,),
        )
        rows = list(cur.fetchall())
    if not rows:
        return "_(no financial data — run `equity ingest --ticker {ticker}` first)_".format(ticker=ticker)
    lines = [
        "| Period | Period end | Revenue ($B) | Gross profit ($B) | Operating income ($B) | Net income ($B) | Capex ($B) | FCF ($B) |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        def b(x):
            return f"{float(x)/1e9:,.2f}" if x is not None else "—"
        lines.append(
            f"| {r['fiscal_period']} | {r['period_end_date'] or '—'} | "
            f"{b(r['revenue'])} | {b(r['gross_profit'])} | "
            f"{b(r['operating_income'])} | {b(r['net_income'])} | "
            f"{b(r['capex'])} | {b(r['free_cash_flow'])} |"
        )
    return "\n".join(lines)


def _company_meta(ticker: str) -> dict:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT ticker, cik, name, market_cap_usd, sector_custom, coverage_tier "
            "FROM companies WHERE ticker = %s",
            (ticker,),
        )
        r = cur.fetchone()
    return r or {}


# ---------- 检索 — 每个 brief section 对应一组检索 query ----------

SECTION_QUERIES: dict[str, list[tuple[str, str]]] = {
    "ai_hardware": [
        ("business_overview", "company business overview main products datacenter AI"),
        ("revenue_segments", "revenue by segment datacenter gaming automotive professional"),
        ("geographic_breakdown", "revenue by geography United States China rest of world export controls"),
        ("customer_concentration", "customer concentration hyperscaler top customers percent revenue"),
        ("supply_chain", "supply chain TSMC HBM CoWoS foundry partner dependency"),
        ("competitive_moat_evidence", "CUDA software ecosystem competitive advantage moat"),
        ("capital_allocation", "capex research and development buyback share repurchase dividend acquisition"),
        ("management_compensation", "executive compensation pay performance metric"),
        ("risk_factors", "risk factors export controls competition substitution inventory"),
    ],
    "utility": [
        ("business_overview", "company business overview generation capacity nuclear gas renewable"),
        ("generation_mix", "generation by fuel type nuclear coal natural gas wind solar capacity"),
        ("datacenter_exposure", "data center hyperscaler power purchase agreement PPA"),
        ("price_hedge", "realized power price hedge ratio commodity exposure"),
        ("capital_allocation", "capex maintenance growth dividend buyback"),
        ("management_compensation", "executive compensation"),
        ("risk_factors", "risk factors regulation commodity price weather operational"),
    ],
    "ai_app": [
        ("business_overview", "business overview product category AI features"),
        ("revenue_segments", "revenue by segment subscription license services"),
        ("nrr_arr", "net retention rate ARR remaining performance obligation"),
        ("ai_adoption", "AI feature adoption Einstein Copilot AIP customer"),
        ("competitive_moat_evidence", "platform vs tool moat data network effect"),
        ("capital_allocation", "capex R&D buyback acquisition"),
        ("risk_factors", "risk factors AI competition LLM platform value migration"),
    ],
    "ai_platform": [
        ("business_overview", "business overview cloud AI platform foundation model"),
        ("revenue_segments", "revenue by segment cloud advertising AI services"),
        ("ai_capex", "AI capex datacenter investment infrastructure spending"),
        ("ai_revenue", "AI revenue Copilot Azure OpenAI Gemini Bedrock"),
        ("competitive_moat_evidence", "platform scale ecosystem first party model partnership"),
        ("capital_allocation", "capex R&D buyback dividend"),
        ("risk_factors", "risk factors AI cost regulation competition"),
    ],
}


def _retrieve_blocks(ticker: str, template: str, *, top_k: int = 5) -> dict[str, list]:
    queries = SECTION_QUERIES.get(template, SECTION_QUERIES["ai_hardware"])
    blocks: dict[str, list] = {}
    for slot, q in queries:
        hits = retrieve(q, ticker=ticker, source_types=["10-K", "10-Q"], top_k=top_k)
        blocks[slot] = hits
    return blocks


def _format_chunks(hits: list) -> str:
    """格式化检索 chunks (与 retrieval/rag.py 风格一致)."""
    if not hits:
        return "_(no relevant chunks found — index more filings)_"
    out = []
    for i, h in enumerate(hits, 1):
        m = h.metadata
        out.append(
            f"#### [{i}] {m.get('source_type', '?')} · {m.get('date', '?')} · "
            f"{m.get('section', '?')} · score={h.score:.2f}"
        )
        out.append(f"url: {m.get('url', '')}")
        out.append("")
        out.append(h.text)
        out.append("")
    return "\n".join(out)


# ---------- 主入口 ----------

def scaffold_brief(ticker: str, *, template: str | None = None) -> str:
    template = template or _infer_template(ticker)[0]
    sub_sector = _infer_template(ticker)[1]
    meta = _company_meta(ticker)
    if not meta:
        return f"[red]ticker {ticker} not in companies table — run `equity ingest --ticker {ticker}` first[/red]"

    fin_md = _financial_summary_md(ticker)
    blocks = _retrieve_blocks(ticker, template)

    today = date.today().isoformat()
    out_dir = PROJECT_ROOT / "vault" / "companies" / ticker
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = out_dir / ".brief_input.md"
    final_path = PROJECT_ROOT / "vault" / "companies" / f"{ticker}.md"
    template_path = PROJECT_ROOT / "generation" / "templates" / f"{template}_brief.md.j2"

    sections_md = []
    for slot, hits in blocks.items():
        sections_md.append(f"### slot: `{slot}`")
        sections_md.append("")
        sections_md.append(_format_chunks(hits))
        sections_md.append("")
        sections_md.append("---")
        sections_md.append("")

    prompt_body = f"""# Brief 生成 prompt — {meta.get('name', ticker)} ({ticker})

> 由 `equity new-company --ticker {ticker}` 自动生成. Claude Code 处理这份 prompt
> 后, 应渲染并写出 `{final_path.relative_to(PROJECT_ROOT)}`.

## 元数据

- ticker: {ticker}
- name: {meta.get('name', ticker)}
- cik: {meta.get('cik', '')}
- market_cap_usd: {meta.get('market_cap_usd', '—')}
- sub_sector: {sub_sector}
- template: {template}
- coverage_tier: {meta.get('coverage_tier') or 'T1'}
- today: {today}

## 模板

模板文件: `{template_path.relative_to(PROJECT_ROOT)}`

请按模板的 Jinja 占位符填值. 标记 `[USER]` 的章节 (5/8/10) **保留占位**, 不要替它写,
因为 PRD §1.2 明确"机器写事实, 人写判断". 标记 `[CC]` 的章节由你生成.

## 财务摘要 (最近 8 季度)

{fin_md}

## 检索到的 SEC filings 片段 (按 section 分组)

每组 chunks 对应模板里的一个具体 slot. 请只用这些 chunks 的内容填模板,
不要加入未引用的事实. 引用时在文字后加 `[#N]` 编号.

{chr(10).join(sections_md)}

## 你需要做的

1. 读模板 `{template_path.relative_to(PROJECT_ROOT)}`.
2. 用上面的财务表 + chunks 填写 `[CC]` 标记的 sections.
3. 渲染好的 markdown 写到 `{final_path.relative_to(PROJECT_ROOT)}`.
4. 在文件末尾"附录 A.2 引用来源"按 `[N] type · date · section · url` 形式列出所有引用.
5. 完成后告诉我, 让我检查并填 [USER] 章节.
"""

    prompt_path.write_text(prompt_body, encoding="utf-8")

    return (
        f"[green]✓ brief input prompt → {prompt_path.relative_to(PROJECT_ROOT)}[/green]\n"
        f"[cyan]Now in Claude Code, say:[/cyan]\n"
        f"  Process @{prompt_path.relative_to(PROJECT_ROOT)}"
    )
