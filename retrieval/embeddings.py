"""bge-m3 本地 embedding — 中英双语, 1024 维, CPU 友好.

首次调用会从 HuggingFace 下载模型权重 (~2GB, MPS/CPU).
后续走本地缓存 (~/.cache/huggingface/).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from storage.settings import get_settings


@lru_cache(maxsize=1)
def _get_model():
    """Lazy load — 只在首次调用时初始化, 避免 import time 卡住."""
    from sentence_transformers import SentenceTransformer

    s = get_settings()
    return SentenceTransformer(s.embedding_model, device=s.embedding_device)


def embed(texts: list[str], *, batch_size: int = 16) -> np.ndarray:
    """返回 shape=(len(texts), 1024) 的 ndarray."""
    if not texts:
        return np.zeros((0, 1024), dtype=np.float32)
    model = _get_model()
    return model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=len(texts) > 8,
        convert_to_numpy=True,
        normalize_embeddings=True,  # 用余弦相似度时必备
    )


def embed_query(text: str) -> np.ndarray:
    """单条 query embedding."""
    return embed([text])[0]


def vector_dim() -> int:
    return _get_model().get_sentence_embedding_dimension() or 1024
