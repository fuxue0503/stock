"""把 analyst_notes 里 summary IS NULL 的文章合并成 prompt 文件 → Claude Code 接力摘要."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from rich.console import Console

from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def generate_queue_prompt(limit: int = 20) -> str:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT n.note_id, n.title, n.author, n.publish_date, n.url, n.raw_text,
                   s.source_name, s.language, s.quality_score
            FROM analyst_notes n LEFT JOIN analyst_sources s ON s.source_id = n.source_id
            WHERE n.summary IS NULL
            ORDER BY n.publish_date DESC NULLS LAST
            LIMIT %s
            """,
            (limit,),
        )
        rows = list(cur.fetchall())

    if not rows:
        return "[yellow]queue empty — run `equity analyst-pull` first or all already processed[/yellow]"

    out_dir = PROJECT_ROOT / "vault" / "analyst_notes"
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = out_dir / f".queue_{date.today().isoformat()}.md"

    sections = []
    for r in rows:
        sections.append(
            f"### note_id: {r['note_id']}\n\n"
            f"- source: {r['source_name']}\n"
            f"- lang: {r['language']} · quality: {r['quality_score']}\n"
            f"- author: {r['author'] or '—'}\n"
            f"- publish_date: {r['publish_date'] or '—'}\n"
            f"- title: {r['title']}\n"
            f"- url: {r['url']}\n\n"
            f"#### Raw text\n\n{(r['raw_text'] or '')[:4000]}\n\n"
            f"---\n"
        )

    body = (
        f"# Analyst notes queue — {date.today()}\n\n"
        f"> 由 `equity analyst-process` 生成. {len(rows)} 篇待摘要文章.\n\n"
        f"## 你需要做的\n\n"
        f"对每篇 note, 给出一个 YAML 块 (按 note_id 索引):\n\n"
        f"```yaml\n"
        f"updates:\n"
        f"  - note_id: <id>\n"
        f"    summary: |\n"
        f"      200 字以内中文摘要, 抓核心论点 + 关键数据\n"
        f"    tickers_mentioned: [NVDA, ...]\n"
        f"    sectors_mentioned: [ai_hardware, ...]\n"
        f"    sentiment: bull|bear|neutral|mixed\n"
        f"    key_points:\n"
        f"      - 第一条核心论点 (一句话)\n"
        f"      - 第二条\n"
        f"      - 第三条 (3-5 条)\n"
        f"```\n\n"
        f"完成后用户跑 `equity analyst-process apply --from <this file>` 写回 DB.\n\n"
        f"## 文章\n\n"
        f"{''.join(sections)}"
    )
    prompt_path.write_text(body, encoding="utf-8")

    return (
        f"[green]✓ {len(rows)} notes → {prompt_path.relative_to(PROJECT_ROOT)}[/green]\n"
        f"[cyan]Process @{prompt_path.relative_to(PROJECT_ROOT)}[/cyan]"
    )
