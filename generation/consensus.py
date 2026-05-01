"""聚合最近 N 天外部观点 → consensus prompt 文件供 Claude Code 接力 (PRD §8.8.3)."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from rich.console import Console

from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def generate_consensus_prompt(ticker: str, window_days: int = 30) -> str:
    cutoff = date.today() - timedelta(days=window_days)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT n.note_id, n.title, n.publish_date, n.url, n.summary, n.sentiment,
                   n.key_points, s.source_name, s.quality_score
            FROM analyst_notes n LEFT JOIN analyst_sources s ON s.source_id = n.source_id
            WHERE %s = ANY(n.tickers_mentioned)
              AND COALESCE(n.publish_date, %s) >= %s
            ORDER BY n.publish_date DESC NULLS LAST
            """,
            (ticker, date.today(), cutoff),
        )
        notes = list(cur.fetchall())

    out_dir = PROJECT_ROOT / "vault" / "analyst_notes"
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = out_dir / f".consensus_{ticker}_{date.today().isoformat()}.md"

    if not notes:
        body = (
            f"# Consensus — {ticker} (last {window_days} days)\n\n"
            f"_No notes mentioning {ticker} in window. Run `equity analyst-pull` + "
            f"`equity analyst-process` (and apply) first._\n"
        )
        prompt_path.write_text(body, encoding="utf-8")
        return f"[yellow]no notes for {ticker} in last {window_days}d[/yellow]"

    # 拉公司层 thesis
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT thesis_id, thesis_type, thesis_text, success_criteria, failure_criteria "
            "FROM theses WHERE ticker = %s AND current_status = 'active'",
            (ticker,),
        )
        my_theses = list(cur.fetchall())

    notes_md = []
    for n in notes:
        notes_md.append(
            f"### note_id={n['note_id']} · {n['source_name']} · {n['publish_date']} · "
            f"sentiment={n['sentiment']}\n"
            f"- url: {n['url']}\n"
            f"- title: {n['title']}\n"
            f"- summary: {n['summary'] or '_(missing)_'}\n"
            f"- key_points: {n['key_points'] or '_(missing)_'}\n"
        )

    theses_md = []
    for t in my_theses:
        theses_md.append(
            f"- thesis #{t['thesis_id']} ({t['thesis_type']}): {t['thesis_text']}"
        )

    body = (
        f"# Consensus prompt — {ticker} (last {window_days} days)\n\n"
        f"> 由 `equity consensus --ticker {ticker}` 生成. {len(notes)} 条相关外部观点.\n\n"
        f"## My active theses on {ticker}\n\n"
        f"{(chr(10).join(theses_md)) or '_no active theses for this ticker_'}\n\n"
        f"## External notes (sorted by publish_date desc)\n\n"
        f"{chr(10).join(notes_md)}\n\n"
        f"## 你需要做的\n\n"
        f"输出一份 consensus snapshot, 形如:\n\n"
        f"```markdown\n"
        f"### Bull themes (按提及频次降序)\n"
        f"1. xxx (N 次, e.g. note_id=1,3,5)\n"
        f"...\n\n"
        f"### Bear themes\n"
        f"...\n\n"
        f"### My view vs consensus\n"
        f"- agreements:\n"
        f"- disagreements:\n"
        f"- blind spots (consensus 未提但你重视的):\n"
        f"```\n\n"
        f"完成后保存到 `vault/analyst_notes/consensus_{ticker}_{date.today().isoformat()}.md`,\n"
        f"用户可选择 `equity consensus apply --from <file>` 写入 consensus_snapshots 表.\n"
    )
    prompt_path.write_text(body, encoding="utf-8")

    return (
        f"[green]✓ {len(notes)} notes → {prompt_path.relative_to(PROJECT_ROOT)}[/green]\n"
        f"[cyan]Process @{prompt_path.relative_to(PROJECT_ROOT)}[/cyan]"
    )
