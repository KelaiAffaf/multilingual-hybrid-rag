"""The search index: chunks + dense vectors + BM25, persisted to disk.

Layout of `index_dir`:
    manifest.json    model, dimensions, chunking params, per-document content hashes
    chunks.jsonl     one Chunk per line, same order as the vector rows
    vectors.npy      float32 matrix, L2-normalized rows

Builds are incremental: a document whose content hash, chunking params and
embedding model are unchanged reuses its stored vectors instead of re-embedding.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from .chunker import chunk_document
from .embeddings import Embedder
from .models import Chunk, Document
from .text import tokenize

log = logging.getLogger(__name__)
INDEX_VERSION = 1


class IndexMismatchError(RuntimeError):
    """The stored index was built with a different embedding model."""


@dataclass
class BuildStats:
    documents: int
    chunks: int
    embedded: int
    reused: int
    seconds: float


class SearchIndex:
    def __init__(self, chunks: list[Chunk], vectors: np.ndarray, manifest: dict):
        if len(chunks) != len(vectors):
            raise ValueError(f"{len(chunks)} chunks but {len(vectors)} vectors")
        self.chunks = chunks
        self.vectors = vectors
        self.manifest = manifest
        self._bm25 = BM25Okapi([tokenize(c.text) for c in chunks]) if chunks else None

    # ---- search primitives -------------------------------------------------

    def dense(self, query_vec: np.ndarray, mask: np.ndarray, k: int) -> list[tuple[int, float]]:
        scores = self.vectors @ query_vec
        scores = np.where(mask, scores, -np.inf)
        top = np.argsort(-scores)[:k]
        return [(int(i), float(scores[i])) for i in top if np.isfinite(scores[i])]

    def lexical(self, query: str, mask: np.ndarray, k: int) -> list[tuple[int, float]]:
        tokens = tokenize(query)
        if not tokens or self._bm25 is None:
            return []
        scores = np.where(mask, self._bm25.get_scores(tokens), -np.inf)
        top = np.argsort(-scores)[:k]
        return [(int(i), float(scores[i])) for i in top if np.isfinite(scores[i]) and scores[i] > 0]

    # ---- persistence -------------------------------------------------------

    def save(self, index_dir: Path) -> None:
        index_dir.mkdir(parents=True, exist_ok=True)
        with (index_dir / "chunks.jsonl").open("w", encoding="utf-8") as f:
            for c in self.chunks:
                f.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")
        np.save(index_dir / "vectors.npy", self.vectors)
        (index_dir / "manifest.json").write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, index_dir: Path, expected_model: str | None = None) -> SearchIndex:
        manifest = json.loads((index_dir / "manifest.json").read_text(encoding="utf-8"))
        if expected_model and manifest.get("embedding_model") != expected_model:
            raise IndexMismatchError(
                f"Index built with {manifest.get('embedding_model')!r}, settings ask for "
                f"{expected_model!r}. Rebuild with `cwa-rag ingest --full`."
            )
        with (index_dir / "chunks.jsonl").open(encoding="utf-8") as f:
            chunks = [Chunk.from_dict(json.loads(line)) for line in f]
        vectors = np.load(index_dir / "vectors.npy")
        return cls(chunks, vectors, manifest)


def build_index(
    docs: list[Document],
    embedder: Embedder,
    chunk_words: int,
    overlap_words: int,
    previous: SearchIndex | None = None,
) -> tuple[SearchIndex, BuildStats]:
    t0 = time.perf_counter()
    params = {"chunk_words": chunk_words, "overlap_words": overlap_words}

    reusable: dict[str, tuple[list[Chunk], np.ndarray]] = {}
    if (
        previous is not None
        and previous.manifest.get("embedding_model") == embedder.name
        and previous.manifest.get("chunking") == params
    ):
        old_hashes = previous.manifest.get("documents", {})
        by_doc: dict[str, list[int]] = {}
        for i, c in enumerate(previous.chunks):
            by_doc.setdefault(c.doc_id, []).append(i)
        for d in docs:
            rows = by_doc.get(d.doc_id)
            if rows and old_hashes.get(d.doc_id) == d.content_hash:
                reusable[d.doc_id] = ([previous.chunks[i] for i in rows], previous.vectors[rows])

    all_chunks: list[Chunk] = []
    parts: list[np.ndarray] = []
    to_embed: list[Chunk] = []
    slots: list[int] = []  # positions in `parts` waiting for new vectors
    for d in docs:
        if d.doc_id in reusable:
            chunks, vecs = reusable[d.doc_id]
            all_chunks.extend(chunks)
            parts.append(vecs)
        else:
            chunks = chunk_document(d, chunk_words, overlap_words)
            all_chunks.extend(chunks)
            to_embed.extend(chunks)
            slots.append(len(parts))
            parts.append(np.empty((len(chunks), embedder.dim), np.float32))

    if to_embed:
        new_vecs = embedder.embed_documents([c.text for c in to_embed])
        offset = 0
        for slot in slots:
            n = len(parts[slot])
            parts[slot] = new_vecs[offset : offset + n]
            offset += n

    vectors = np.vstack(parts) if parts else np.zeros((0, embedder.dim), np.float32)
    manifest = {
        "version": INDEX_VERSION,
        "embedding_model": embedder.name,
        "dim": embedder.dim,
        "chunking": params,
        "documents": {d.doc_id: d.content_hash for d in docs},
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    stats = BuildStats(
        documents=len(docs),
        chunks=len(all_chunks),
        embedded=len(to_embed),
        reused=len(all_chunks) - len(to_embed),
        seconds=round(time.perf_counter() - t0, 2),
    )
    log.info("index built", extra={"stats": stats.__dict__})
    return SearchIndex(all_chunks, vectors, manifest), stats
