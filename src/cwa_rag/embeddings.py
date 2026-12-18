"""Embedding backends behind one small interface.

- FastEmbedEmbedder: real multilingual model through ONNX Runtime (CPU, no PyTorch).
- HashingEmbedder: deterministic character n-gram hashing. No download, no network.
  Used by the test suite and as a smoke-test backend; not meant for quality.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from typing import Protocol

import numpy as np


class Embedder(Protocol):
    name: str
    dim: int

    def embed_documents(self, texts: Sequence[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


def _normalize(m: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return (m / np.clip(norms, 1e-12, None)).astype(np.float32)


class FastEmbedEmbedder:
    def __init__(self, model_name: str, batch_size: int = 32):
        from fastembed import TextEmbedding  # imported lazily: heavy, optional in tests

        self.name = model_name
        self._model = TextEmbedding(model_name)
        self._batch = batch_size
        self.dim = int(next(iter(self._model.embed(["probe"]))).shape[0])

    def embed_documents(self, texts: Sequence[str]) -> np.ndarray:
        vecs = list(self._model.embed(list(texts), batch_size=self._batch))
        return _normalize(np.vstack(vecs)) if vecs else np.zeros((0, self.dim), np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        return _normalize(np.asarray(next(iter(self._model.query_embed(text)))))


class HashingEmbedder:
    def __init__(self, dim: int = 512, ngram: int = 4):
        self.name = f"hashing-{dim}-{ngram}"
        self.dim = dim
        self._n = ngram

    def _vec(self, text: str) -> np.ndarray:
        v = np.zeros(self.dim, np.float32)
        t = f" {text.lower()} "
        for i in range(max(1, len(t) - self._n + 1)):
            h = int.from_bytes(hashlib.blake2b(t[i : i + self._n].encode(), digest_size=8).digest(), "little")
            v[h % self.dim] += 1.0 if (h >> 63) & 1 else -1.0
        return v

    def embed_documents(self, texts: Sequence[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), np.float32)
        return _normalize(np.vstack([self._vec(t) for t in texts]))

    def embed_query(self, text: str) -> np.ndarray:
        return _normalize(self._vec(text))


def make_embedder(model_name: str) -> Embedder:
    if model_name.startswith("hashing"):
        return HashingEmbedder()
    return FastEmbedEmbedder(model_name)
