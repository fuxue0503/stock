"""RAG 检索 — query → metadata filter → 语义检索 → 带引用的 chunks.

PRD §1.2 + §8.3 要求: 所有答案必须能追溯到 (ticker, type, date, section) 元数据
+ EDGAR 原文链接.

由于本系统不调 Anthropic API, 这里只输出"准备好喂给 LLM 的 prompt 文件",
然后用户在 Claude Code 会话里说"处理这个 prompt 文件", 由我 (Claude Code)
读取并合成答案.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from retrieval.embeddings import embed_query
from retrieval.vector_store import Hit, search


@dataclass(slots=True)
class RagResult:
    query: str
    hits: list[Hit]
    prompt_path: Path | None = None


def retrieve(
    query: str,
    *,
    ticker: str | list[str] | None = None,
    source_types: list[str] | None = None,
    top_k: int = 8,
) -> list[Hit]:
    filt: dict[str, Any] = {}
    if ticker:
        filt["ticker"] = ticker if isinstance(ticker, list) else ticker
    if source_types:
        filt["source_type"] = source_types
    qv = embed_query(query)
    return search(qv, top_k=top_k, filter_dict=filt)


def format_prompt(query: str, hits: list[Hit]) -> str:
    """把 query + 检索结果格式化成 Claude Code 可以直接读的 markdown prompt."""
    lines = [
        "# RAG Prompt — equity ask",
        "",
        f"## Query",
        "",
        f"> {query}",
        "",
        "## Instructions",
        "",
        "Answer the query using ONLY the chunks below. Quote sparingly. "
        "Every claim must cite (ticker, source_type, date, section) — see "
        "[#] markers. If the chunks don't support an answer, say so explicitly.",
        "",
        "## Retrieved Chunks",
        "",
    ]
    for i, h in enumerate(hits, 1):
        m = h.metadata
        lines.append(
            f"### [{i}] {m.get('ticker', '?')} · {m.get('source_type', '?')} · "
            f"{m.get('date', '?')} · {m.get('section', '?')}"
        )
        lines.append(f"score: {h.score:.3f} · url: {m.get('url', '')}")
        lines.append("")
        lines.append(h.text)
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def write_prompt_file(query: str, hits: list[Hit], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(format_prompt(query, hits), encoding="utf-8")
    return out_path
