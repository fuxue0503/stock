"""Apply 处理器: 解析 Claude Code 返回的 YAML 块, 写回 DB."""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from rich.console import Console

from storage.db.connection import get_conn

console = Console()


def _extract_yaml_block(md: str, key: str) -> dict | list:
    """从 markdown 文件里抽取 ```yaml ...``` 块, 解析后返回顶层 key 的 value."""
    matches = re.findall(r"```yaml\s*\n(.*?)```", md, re.DOTALL)
    for raw in matches:
        try:
            data = yaml.safe_load(raw)
            if isinstance(data, dict) and key in data:
                return data[key]
        except yaml.YAMLError:
            continue
    raise ValueError(f"no yaml block with key={key!r} found in markdown")


# ---------- thesis-check apply ----------

def apply_thesis_review(file_path: Path) -> int:
    md = file_path.read_text(encoding="utf-8")
    verdicts = _extract_yaml_block(md, "verdicts")
    if not isinstance(verdicts, list):
        raise ValueError("verdicts block must be a list")

    n_company, n_macro = 0, 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for v in verdicts:
            if "thesis_id" in v:
                cur.execute(
                    """
                    INSERT INTO thesis_reviews (thesis_id, review_date, fiscal_period, verdict, evidence, note)
                    VALUES (%s, CURRENT_DATE, %s, %s, %s, %s)
                    """,
                    (
                        int(v["thesis_id"]),
                        v.get("fiscal_period"),
                        v["verdict"],
                        v.get("evidence", ""),
                        v.get("note", ""),
                    ),
                )
                cur.execute(
                    "UPDATE theses SET last_review_date = CURRENT_DATE WHERE thesis_id = %s",
                    (int(v["thesis_id"]),),
                )
                n_company += 1
            elif "macro_thesis_id" in v:
                cur.execute(
                    """
                    UPDATE macro_theses
                    SET last_review_date = CURRENT_DATE,
                        current_status = COALESCE(%s, current_status)
                    WHERE macro_thesis_id = %s
                    """,
                    (v.get("status"), int(v["macro_thesis_id"])),
                )
                n_macro += 1
    console.print(f"[green]✓ applied {n_company} company reviews + {n_macro} macro updates[/green]")
    return n_company + n_macro


# ---------- analyst-process apply ----------

def apply_analyst_updates(file_path: Path) -> int:
    md = file_path.read_text(encoding="utf-8")
    updates = _extract_yaml_block(md, "updates")
    if not isinstance(updates, list):
        raise ValueError("updates block must be a list")

    n = 0
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        for u in updates:
            cur.execute(
                """
                UPDATE analyst_notes SET
                  summary = %s,
                  tickers_mentioned = %s,
                  sectors_mentioned = %s,
                  sentiment = %s,
                  key_points = to_jsonb(%s::text[])
                WHERE note_id = %s
                """,
                (
                    u.get("summary", ""),
                    u.get("tickers_mentioned", []),
                    u.get("sectors_mentioned", []),
                    u.get("sentiment", "neutral"),
                    u.get("key_points", []),
                    int(u["note_id"]),
                ),
            )
            n += cur.rowcount
    console.print(f"[green]✓ updated {n} analyst notes[/green]")
    return n
