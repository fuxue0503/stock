"""Qdrant 向量库 — 存 filing chunks + transcripts + 外部观点 chunks.

PRD §7.3 metadata schema: ticker / source_type / date / section / language
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchAny,
    MatchValue,
    PointStruct,
    VectorParams,
)

from retrieval.embeddings import vector_dim
from storage.settings import get_settings


@dataclass(slots=True)
class Hit:
    score: float
    text: str
    metadata: dict[str, Any]


def _client() -> QdrantClient:
    s = get_settings()
    return QdrantClient(url=s.qdrant_url)


def ensure_collection() -> None:
    s = get_settings()
    c = _client()
    try:
        c.get_collection(s.qdrant_collection)
        return
    except (UnexpectedResponse, Exception):  # noqa: BLE001
        pass
    c.create_collection(
        collection_name=s.qdrant_collection,
        vectors_config=VectorParams(size=vector_dim(), distance=Distance.COSINE),
    )


def _stable_id(text: str, metadata: dict[str, Any]) -> int:
    """从 (source_id, chunk_idx, ticker) 生成稳定 64-bit ID, 重复入库幂等."""
    key = (
        f"{metadata.get('source_id', '')}::"
        f"{metadata.get('chunk_idx', '')}::"
        f"{metadata.get('ticker', '')}::"
        f"{hashlib.md5(text[:200].encode('utf-8')).hexdigest()}"
    )
    h = hashlib.md5(key.encode("utf-8")).digest()
    # Qdrant 接受无符号 64-bit; 取 8 字节
    return int.from_bytes(h[:8], "big") & ((1 << 63) - 1)


def upsert_chunks(chunks: list, vectors: np.ndarray) -> int:
    """chunks: list[Chunk]; vectors: shape=(N, dim)."""
    if not chunks:
        return 0
    ensure_collection()
    s = get_settings()
    points = []
    for i, (chunk, vec) in enumerate(zip(chunks, vectors, strict=True)):
        meta = {**chunk.metadata, "chunk_idx": i}
        payload = {**meta, "text": chunk.text}
        points.append(
            PointStruct(id=_stable_id(chunk.text, meta), vector=vec.tolist(), payload=payload)
        )
    _client().upsert(collection_name=s.qdrant_collection, points=points)
    return len(points)


def search(
    query_vector: np.ndarray,
    *,
    top_k: int = 8,
    filter_dict: dict[str, Any] | None = None,
) -> list[Hit]:
    """metadata filter 形式: {'ticker': 'NVDA'}, {'ticker': ['NVDA','AMD']},
    {'source_type': '10-Q', 'date': {'gte': '2024-01-01'}}"""
    s = get_settings()
    must = _build_filter(filter_dict or {})
    res = _client().search(
        collection_name=s.qdrant_collection,
        query_vector=query_vector.tolist(),
        query_filter=Filter(must=must) if must else None,
        limit=top_k,
        with_payload=True,
    )
    out: list[Hit] = []
    for r in res:
        payload = dict(r.payload or {})
        text = payload.pop("text", "")
        out.append(Hit(score=float(r.score), text=text, metadata=payload))
    return out


def _build_filter(d: dict[str, Any]) -> list[FieldCondition]:
    must: list[FieldCondition] = []
    for k, v in d.items():
        if isinstance(v, list):
            must.append(FieldCondition(key=k, match=MatchAny(any=v)))
        else:
            must.append(FieldCondition(key=k, match=MatchValue(value=v)))
    return must


def collection_count() -> int:
    s = get_settings()
    try:
        info = _client().get_collection(s.qdrant_collection)
        return int(info.points_count or 0)
    except (UnexpectedResponse, Exception):  # noqa: BLE001
        return 0
