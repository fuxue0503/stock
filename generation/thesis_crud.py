"""Thesis CRUD — equity thesis add/list/show.

写 PRD §8.5 的 theses + macro_theses 表; 同步 markdown vault 文件以备人工查阅.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from rich.console import Console
from rich.table import Table

from storage.db.connection import get_conn
from storage.settings import PROJECT_ROOT

console = Console()


# ---------- 公司层 thesis ----------

def add_company_thesis(yaml_path: Path) -> int:
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    required = {"ticker", "type", "thesis_text", "success_criteria", "failure_criteria"}
    missing = required - set(data)
    if missing:
        raise ValueError(f"YAML 缺字段: {missing}")
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO theses (
                ticker, thesis_text, thesis_type, written_date,
                success_criteria, failure_criteria, current_status, last_review_date
            ) VALUES (%s, %s, %s, %s, %s, %s, 'active', NULL)
            RETURNING thesis_id
            """,
            (
                data["ticker"].upper(),
                data["thesis_text"],
                data["type"],
                data.get("written_date") or date.today(),
                data["success_criteria"],
                data["failure_criteria"],
            ),
        )
        thesis_id = cur.fetchone()["thesis_id"]
    _write_company_markdown(thesis_id, data)
    return thesis_id


def _write_company_markdown(thesis_id: int, data: dict) -> Path:
    out = (
        PROJECT_ROOT / "vault" / "theses" / "company"
        / f"{data['ticker'].upper()}_{thesis_id:04d}.md"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    body = (
        f"---\n"
        f"thesis_id: {thesis_id}\n"
        f"ticker: {data['ticker'].upper()}\n"
        f"type: {data['type']}\n"
        f"written_date: {data.get('written_date') or date.today()}\n"
        f"current_status: active\n"
        f"---\n\n"
        f"# {data['ticker'].upper()} thesis #{thesis_id}\n\n"
        f"## Thesis\n\n{data['thesis_text']}\n\n"
        f"## Success criteria\n\n{data['success_criteria']}\n\n"
        f"## Failure criteria\n\n{data['failure_criteria']}\n\n"
        f"## Reviews\n\n_(empty until first equity thesis-check run)_\n"
    )
    out.write_text(body, encoding="utf-8")
    return out


# ---------- 宏观层 thesis ----------

def add_macro_thesis(yaml_path: Path) -> int:
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    required = {"title", "thesis_text", "success_criteria", "failure_criteria"}
    missing = required - set(data)
    if missing:
        raise ValueError(f"YAML 缺字段: {missing}")
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO macro_theses (
                title, thesis_text, related_series, related_sectors, written_date,
                success_criteria, failure_criteria, current_status, last_review_date
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'active', NULL)
            RETURNING macro_thesis_id
            """,
            (
                data["title"],
                data["thesis_text"],
                data.get("related_series", []),
                data.get("related_sectors", []),
                data.get("written_date") or date.today(),
                data["success_criteria"],
                data["failure_criteria"],
            ),
        )
        macro_id = cur.fetchone()["macro_thesis_id"]
    _write_macro_markdown(macro_id, data)
    return macro_id


def _write_macro_markdown(macro_id: int, data: dict) -> Path:
    title = data["title"]
    out = PROJECT_ROOT / "vault" / "theses" / "macro" / f"{title}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    body = (
        f"---\n"
        f"macro_thesis_id: {macro_id}\n"
        f"title: {title}\n"
        f"related_series: {data.get('related_series', [])}\n"
        f"related_sectors: {data.get('related_sectors', [])}\n"
        f"current_status: active\n"
        f"---\n\n"
        f"# Macro Thesis: {title}\n\n"
        f"## Thesis\n\n{data['thesis_text']}\n\n"
        f"## Success criteria\n\n{data['success_criteria']}\n\n"
        f"## Failure criteria\n\n{data['failure_criteria']}\n\n"
        f"## Reviews\n\n_(empty until first equity thesis-check run)_\n"
    )
    out.write_text(body, encoding="utf-8")
    return out


# ---------- 列表 / 详情 ----------

def list_all() -> Table:
    table = Table(title="active theses (company + macro)", show_lines=False)
    table.add_column("Layer")
    table.add_column("ID", justify="right")
    table.add_column("Ticker / Title")
    table.add_column("Type", justify="center")
    table.add_column("Written")
    table.add_column("Last review")
    table.add_column("Status", justify="center")

    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT thesis_id AS id, ticker AS label, thesis_type, written_date,
                   last_review_date, current_status
            FROM theses
            WHERE current_status = 'active'
            ORDER BY thesis_id
            """
        )
        for r in cur.fetchall():
            table.add_row(
                "company",
                str(r["id"]),
                r["label"] or "—",
                r["thesis_type"] or "—",
                str(r["written_date"]) if r["written_date"] else "—",
                str(r["last_review_date"]) if r["last_review_date"] else "—",
                r["current_status"],
            )
        cur.execute(
            """
            SELECT macro_thesis_id AS id, title AS label, written_date,
                   last_review_date, current_status
            FROM macro_theses
            WHERE current_status = 'active'
            ORDER BY macro_thesis_id
            """
        )
        for r in cur.fetchall():
            table.add_row(
                "macro",
                str(r["id"]),
                r["label"] or "—",
                "—",
                str(r["written_date"]) if r["written_date"] else "—",
                str(r["last_review_date"]) if r["last_review_date"] else "—",
                r["current_status"],
            )
    return table
