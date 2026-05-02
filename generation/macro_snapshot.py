"""Macro snapshot prompt 生成器 — PRD §8.7.2.

用法:
  uv run equity macro-snapshot
  → vault/macro/snapshots/.draft_<YYYY-Www>.md
  在 Claude Code 里说: Process @vault/macro/snapshots/.draft_2026-W18.md
  → 我会读关键宏观变化 + active 宏观 thesis → 写出最终 YYYY-Www.md
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import yaml
from rich.console import Console

from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


def _iso_week(d: date) -> str:
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _load_macro_indicators() -> list[tuple[str, dict]]:
    cfg = yaml.safe_load(
        (PROJECT_ROOT / "config" / "macro_indicators.yaml").read_text(encoding="utf-8")
    )
    out: list[tuple[str, dict]] = []
    for theme, series in cfg.get("themes", {}).items():
        for s in series:
            out.append((theme, s))
    return out


def _series_change(series_id: str, days: int = 7) -> dict:
    """返回该 series 最近 N 天变化. 用 timedelta 参数化避免 INTERVAL 字符串拼接."""
    from datetime import timedelta

    delta = timedelta(days=days)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            WITH latest AS (
                SELECT obs_value, obs_date FROM macro_observations
                WHERE series_id = %s ORDER BY obs_date DESC LIMIT 1
            ),
            prior AS (
                SELECT obs_value, obs_date FROM macro_observations
                WHERE series_id = %s AND obs_date <= (SELECT obs_date FROM latest) - %s::interval
                ORDER BY obs_date DESC LIMIT 1
            )
            SELECT (SELECT obs_value FROM latest)::float8 AS latest,
                   (SELECT obs_date  FROM latest)        AS latest_date,
                   (SELECT obs_value FROM prior)::float8 AS prior,
                   (SELECT obs_date  FROM prior)        AS prior_date
            """,
            (series_id, series_id, delta),
        )
        r = cur.fetchone() or {}
    return r


def _format_change_md(theme: str, series_list: list[dict]) -> str:
    lines = [f"### {theme.replace('_', ' ').title()}", ""]
    lines.append("| Series | Latest | Prior (~ 1 wk) | Δ | As of |")
    lines.append("|---|---:|---:|---:|---|")
    for s in series_list:
        latest = s.get("latest")
        prior = s.get("prior")
        if latest is None:
            continue
        diff = "—"
        if latest is not None and prior is not None:
            d = latest - prior
            sign = "+" if d > 0 else ""
            diff = f"{sign}{d:.3f}"
        prior_str = f"{prior:.3f}" if prior is not None else "—"
        lines.append(
            f"| {s['name']} (`{s['id']}`) | {latest:.3f} | "
            f"{prior_str} | {diff} | {s.get('latest_date', '—')} |"
        )
    lines.append("")
    return "\n".join(lines)


def _active_macro_theses() -> list[dict]:
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT macro_thesis_id, title, thesis_text, related_sectors, related_series,
                   current_status, last_review_date
            FROM macro_theses
            WHERE current_status = 'active'
            ORDER BY macro_thesis_id
            """
        )
        return list(cur.fetchall())


def generate_snapshot_prompt(week: str | None = None) -> str:
    """生成 prompt 文件供 Claude Code 接力填充本周宏观叙事."""
    today = date.today()
    week_label = week or _iso_week(today)

    # 收集宏观指标快照
    by_theme: dict[str, list[dict]] = {}
    for theme, s in _load_macro_indicators():
        if str(s["id"]).startswith("CUSTOM:"):
            # CUSTOM series 通常按季度更新, 不放周快照
            continue
        ch = _series_change(s["id"], days=7)
        if not ch.get("latest"):
            continue
        by_theme.setdefault(theme, []).append(
            {**ch, "id": s["id"], "name": s.get("name", s["id"])}
        )

    # 宏观 thesis
    theses = _active_macro_theses()
    thesis_block = ""
    if theses:
        rows = ["| ID | Title | Last review | Status |", "|---|---|---|---|"]
        for t in theses:
            rows.append(
                f"| #{t['macro_thesis_id']} | {t['title']} | "
                f"{t['last_review_date'] or '—'} | {t['current_status']} |"
            )
        thesis_block = "\n".join(rows)
    else:
        thesis_block = "_no active macro theses; run `equity thesis add-macro --from ...`_"

    # 拼 prompt
    out_dir = PROJECT_ROOT / "vault" / "macro" / "snapshots"
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = out_dir / f".draft_{week_label}.md"
    final_path = out_dir / f"{week_label}.md"

    sections_md = []
    for theme, rows in by_theme.items():
        sections_md.append(_format_change_md(theme, rows))

    prompt_body = f"""# Macro Snapshot Prompt — {week_label}

> 由 `equity macro-snapshot` 生成 ({today}).
> Claude Code 读完此文件后, 应渲染并写出 `{final_path.relative_to(PROJECT_ROOT)}`.

## 关键指标变化（最近 ~ 1 周）

{chr(10).join(sections_md) if sections_md else '_no macro data_'}

## Active 宏观 thesis

{thesis_block}

## 你需要做的

1. 读上面的指标 + thesis 列表.
2. 在最终 `{final_path.relative_to(PROJECT_ROOT)}` 中输出三段:
   - **关键变化** — 选 3-5 项变化幅度最显著或对 AI 赛道含义最大的指标, 一句话总结
   - **对 AI 赛道的影响推演** — 围绕 ai_models / ai_apps / ai_hardware / power 4 个赛道, 用因果链解释本周变化的潜在影响
   - **Active 宏观 thesis 状态** — 对每条 thesis 给 🟢 active / 🟡 mixed / 🔴 challenged 标签 + 一句话理由
   - **本周前瞻** — 列出未来 7 天值得追踪的事件 (财报 / 宏观数据 / 政策)
3. 文末附上"_generated by Claude Code via prompt file workflow_" 标记.
4. 完成后告诉我, 我审阅是否需要调整.
"""

    prompt_path.write_text(prompt_body, encoding="utf-8")

    return (
        f"[green]✓ macro snapshot prompt → {prompt_path.relative_to(PROJECT_ROOT)}[/green]\n"
        f"[cyan]Now in Claude Code, say:[/cyan]\n"
        f"  Process @{prompt_path.relative_to(PROJECT_ROOT)}"
    )
