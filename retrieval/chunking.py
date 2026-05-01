"""按 PRD §7.3 chunk 策略切分文本.

- 10-K/10-Q: 按 Item 拆 → 每 chunk 800-1200 tokens, overlap 200
- Transcripts: 按 speaker turn 切, 相邻合并
- 我们用粗略的 token 估计 (1 token ≈ 4 chars), 这对 retrieval 够用了

每个 chunk 会带 metadata: ticker / source_type / date / section / language
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


CHARS_PER_TOKEN = 4
TARGET_TOKENS = 1000      # 中位 ≈ 1000 tokens / chunk
TARGET_CHARS = TARGET_TOKENS * CHARS_PER_TOKEN
OVERLAP_TOKENS = 200
OVERLAP_CHARS = OVERLAP_TOKENS * CHARS_PER_TOKEN


@dataclass(slots=True)
class Chunk:
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


def _split_paragraphs(text: str) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    # 过长段落再按句子拆
    out: list[str] = []
    for p in paras:
        if len(p) <= TARGET_CHARS * 2:
            out.append(p)
            continue
        # 简单句子切分 (英文句号 + 空格), 不依赖 nltk
        for sent in re.split(r"(?<=[\.\?\!])\s+(?=[A-Z])", p):
            if sent.strip():
                out.append(sent.strip())
    return out


def chunk_text(
    text: str,
    metadata: dict[str, Any],
    *,
    target_chars: int = TARGET_CHARS,
    overlap_chars: int = OVERLAP_CHARS,
) -> list[Chunk]:
    """把单段长文本切成多个 chunk, 每个带相同 metadata."""
    paras = _split_paragraphs(text)
    chunks: list[Chunk] = []
    buffer = ""
    for p in paras:
        candidate = (buffer + "\n\n" + p).strip() if buffer else p
        if len(candidate) <= target_chars:
            buffer = candidate
            continue
        # flush 当前 buffer
        if buffer:
            chunks.append(Chunk(text=buffer, metadata=dict(metadata)))
            # overlap: 把 buffer 末尾 overlap_chars 字接到下一段开头
            overlap_tail = buffer[-overlap_chars:] if overlap_chars else ""
            buffer = (overlap_tail + "\n\n" + p).strip()
        else:
            # 单段就超长, 强切
            for i in range(0, len(p), target_chars - overlap_chars):
                seg = p[i : i + target_chars]
                if seg.strip():
                    chunks.append(Chunk(text=seg, metadata=dict(metadata)))
            buffer = ""
    if buffer.strip():
        chunks.append(Chunk(text=buffer, metadata=dict(metadata)))
    return chunks


def chunk_filing_sections(
    sections: list,
    *,
    base_metadata: dict[str, Any],
) -> list[Chunk]:
    """对每个 FilingSection 单独切, 把 item / title 加进 metadata."""
    out: list[Chunk] = []
    for sec in sections:
        meta = {**base_metadata, "section": sec.item, "section_title": sec.title}
        out.extend(chunk_text(sec.text, meta))
    return out


def chunk_transcript(
    text: str,
    *,
    base_metadata: dict[str, Any],
) -> list[Chunk]:
    """Earnings call transcript: 按 speaker turn (一个段落 = 一位发言)."""
    return chunk_text(text, base_metadata)
