"""Postgres 连接 — psycopg3 + 简单的连接池."""

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from storage.settings import get_settings


@contextmanager
def get_conn(autocommit: bool = False) -> Iterator[psycopg.Connection]:
    """单连接, 用 `with get_conn() as conn:` 块包裹用法."""
    settings = get_settings()
    with psycopg.connect(settings.postgres_dsn, autocommit=autocommit, row_factory=dict_row) as conn:
        yield conn


def init_db() -> None:
    """加载 schema.sql, 幂等 (CREATE TABLE IF NOT EXISTS)."""
    schema_path = get_settings().vault_path.parent / "storage" / "db" / "schema.sql"
    if not schema_path.exists():
        from pathlib import Path
        schema_path = Path(__file__).resolve().parent / "schema.sql"
    sql = schema_path.read_text(encoding="utf-8")
    with get_conn(autocommit=True) as conn, conn.cursor() as cur:
        cur.execute(sql)
