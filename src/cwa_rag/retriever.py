"""Hybrid retrieval: BM25 + dense vectors, fused with Reciprocal Rank Fusion.

Why hybrid: BM25 nails exact terms (MCP, SKILL.md, RRF, Darija); dense vectors
catch paraphrases and cross-lingual matches (a French question, an English post).
RRF fuses ranks, not raw scores, so the two scales never need calibrating.

After fusion:
- translation dedupe: the same post in EN and FR counts once, in the reader's language
- diversity cap: at most `max_chunks_per_post` chunks per post
- optional cross-encoder rerank of the fused shortlist
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from .embeddings import Embedder
from .expansion import GlossaryExpander
from .index import SearchIndex
from .models import Hit
from .text import fold

Mode = Literal["bm25", "dense", "hybrid"]

_FR_MARKERS = frozenset(
    [
        "le",
        "la",
        "les",
        "des",
        "une",
        "est",
        "sont",
        "pour",
        "avec",
        "dans",
        "que",
        "qui",
        "quoi",
        "comment",
        "pourquoi",
        "quel",
        "quelle",
        "quels",
        "quelles",
        "est-ce",
        "mon",
        "ma",
        "mes",
        "votre",
        "vos",
        "du",
        "au",
        "aux",
        "cette",
        "ces",
        "entre",
    ]
)


def detect_lang(text: str) -> str:
    """Two-language heuristic, good enough to pick EN vs FR for a short query."""
    words = fold(text).replace("'", " ").replace("’", " ").split()
    if not words:
        return "en"
    fr = sum(w in _FR_MARKERS for w in words)
    accents = sum(c in "éèêàùçôîâû" for c in text.lower())
    return "fr" if fr * 2 + accents >= max(2, len(words) // 4) else "en"


@dataclass
class Filters:
    lang: str | None = None  # hard filter; None = search both languages
    series: str | None = None
    tags: list[str] = field(default_factory=list)


def rrf_fuse(rankings: dict[str, list[int]], k: int = 60) -> dict[int, tuple[float, dict[str, int]]]:
    fused: dict[int, tuple[float, dict[str, int]]] = {}
    for name, ranked in rankings.items():
        for rank, idx in enumerate(ranked, start=1):
            score, ranks = fused.get(idx, (0.0, {}))
            ranks[name] = rank
            fused[idx] = (score + 1.0 / (k + rank), ranks)
    return fused


class Reranker:
    def __init__(self, model_name: str):
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        self._model = TextCrossEncoder(model_name)

    def scores(self, query: str, texts: list[str]) -> list[float]:
        return [float(s) for s in self._model.rerank(query, texts)]


class HybridRetriever:
    def __init__(
        self,
        index: SearchIndex,
        embedder: Embedder,
        candidates: int = 30,
        rrf_k: int = 60,
        max_chunks_per_post: int = 2,
        reranker: Reranker | None = None,
        expander: GlossaryExpander | None = None,
    ):
        self.index = index
        self.embedder = embedder
        self.candidates = candidates
        self.rrf_k = rrf_k
        self.max_per_post = max_chunks_per_post
        self.reranker = reranker
        self.expander = expander
        self._langs_by_slug: dict[str, set[str]] = {}
        for c in index.chunks:
            self._langs_by_slug.setdefault(c.slug, set()).add(c.lang)

    def _mask(self, f: Filters) -> np.ndarray:
        wanted_tags = {t.lower() for t in f.tags}
        return np.array(
            [
                (f.lang is None or c.lang == f.lang)
                and (f.series is None or (c.series or "").lower() == f.series.lower())
                and (not wanted_tags or wanted_tags & {t.lower() for t in c.tags})
                for c in self.index.chunks
            ],
            dtype=bool,
        )

    def search(
        self,
        query: str,
        k: int = 6,
        filters: Filters | None = None,
        mode: Mode = "hybrid",
        prefer_lang: str | None = None,
    ) -> list[Hit]:
        filters = filters or Filters()
        mask = self._mask(filters)
        if not mask.any():
            return []
        prefer_lang = prefer_lang or filters.lang or detect_lang(query)

        qvec = self.embedder.embed_query(query)
        sims = self.index.vectors @ qvec
        rankings: dict[str, list[int]] = {}
        if mode in ("dense", "hybrid"):
            rankings["dense"] = [i for i, _ in self.index.dense(qvec, mask, self.candidates)]
        if mode in ("bm25", "hybrid"):
            lexical_query = self.expander.expand(query) if self.expander else query
            rankings["bm25"] = [i for i, _ in self.index.lexical(lexical_query, mask, self.candidates)]

        fused = rrf_fuse(rankings, self.rrf_k)
        ordered = sorted(fused.items(), key=lambda kv: -kv[1][0])
        hits = [
            Hit(self.index.chunks[i], score=s, similarity=float(sims[i]), ranks=r) for i, (s, r) in ordered
        ]
        hits = self._dedupe_translations(hits, prefer_lang)

        if self.reranker is not None and hits:
            shortlist = hits[: max(k * 3, 15)]
            scores = self.reranker.scores(query, [h.chunk.text for h in shortlist])
            for hit, s in zip(shortlist, scores, strict=True):
                hit.score = s
            hits = sorted(shortlist, key=lambda h: -h.score)
            for rank, hit in enumerate(hits, start=1):
                hit.ranks["rerank"] = rank

        return self._diversify(hits, k)

    def _dedupe_translations(self, hits: list[Hit], prefer_lang: str) -> list[Hit]:
        """A post that exists in the reader's language is shown in that language only.
        Posts written in one language only stay, whatever the query language:
        that is how a French question still reaches an English-only post."""
        return [
            h
            for h in hits
            if h.chunk.lang == prefer_lang or prefer_lang not in self._langs_by_slug[h.chunk.slug]
        ]

    def _diversify(self, hits: list[Hit], k: int) -> list[Hit]:
        out: list[Hit] = []
        per_post: dict[str, int] = {}
        for h in hits:
            n = per_post.get(h.chunk.slug, 0)
            if n >= self.max_per_post:
                continue
            per_post[h.chunk.slug] = n + 1
            out.append(h)
            if len(out) == k:
                break
        return out
