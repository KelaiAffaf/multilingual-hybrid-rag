"""RagPipeline: the one object the API, the CLI and the eval harness talk to."""

from __future__ import annotations

import logging
import time
from contextlib import contextmanager

from .config import Settings
from .embeddings import Embedder, make_embedder
from .expansion import GlossaryExpander
from .generator import (
    LLM,
    NOT_FOUND,
    REFUSAL,
    SYSTEM_PROMPT,
    ExtractiveLLM,
    build_user_prompt,
    citations_for,
    make_llm,
    validate_citations,
)
from .index import SearchIndex
from .models import Answer, Hit
from .retriever import Filters, HybridRetriever, Mode, Reranker, detect_lang

log = logging.getLogger(__name__)


@contextmanager
def _timer(timings: dict[str, float], name: str):
    t0 = time.perf_counter()
    yield
    timings[name] = round((time.perf_counter() - t0) * 1000, 1)


class RagPipeline:
    def __init__(
        self,
        retriever: HybridRetriever,
        llm: LLM | None = None,
        top_k: int = 6,
        min_relevance: float = 0.0,
    ):
        self.retriever = retriever
        self.llm = llm
        self.extractive = ExtractiveLLM()
        self.top_k = top_k
        self.min_relevance = min_relevance

    @classmethod
    def from_settings(cls, s: Settings, embedder: Embedder | None = None) -> RagPipeline:
        embedder = embedder or make_embedder(s.embedding_model)
        index = SearchIndex.load(s.index_dir, expected_model=embedder.name)
        retriever = HybridRetriever(
            index,
            embedder,
            candidates=s.candidates,
            rrf_k=s.rrf_k,
            max_chunks_per_post=s.max_chunks_per_post,
            reranker=Reranker(s.rerank_model) if s.rerank else None,
            expander=(
                GlossaryExpander.from_file(s.glossary_path)
                if s.query_expansion and s.glossary_path.exists()
                else None
            ),
        )
        llm = make_llm(s.llm_provider, s.llm_api_key, s.llm_model, s.llm_base_url, s.llm_timeout_s)
        return cls(retriever, llm, top_k=s.top_k, min_relevance=s.min_relevance)

    def search(
        self, query: str, k: int | None = None, filters: Filters | None = None, mode: Mode = "hybrid"
    ) -> list[Hit]:
        return self.retriever.search(query, k or self.top_k, filters, mode)

    def ask(self, question: str, filters: Filters | None = None, k: int | None = None) -> Answer:
        timings: dict[str, float] = {}
        lang = detect_lang(question)
        with _timer(timings, "retrieve"):
            hits = self.retriever.search(question, k or self.top_k, filters, prefer_lang=lang)

        if not hits or max(h.similarity for h in hits) < self.min_relevance:
            return Answer(question, REFUSAL.get(lang, REFUSAL["en"]), [], grounded=False, timings_ms=timings)

        with _timer(timings, "generate"):
            if self.llm is None:
                raw = self.extractive.answer(question, hits)
            else:
                raw = self.llm.complete(SYSTEM_PROMPT, build_user_prompt(question, hits))

        if NOT_FOUND in raw:
            return Answer(question, REFUSAL.get(lang, REFUSAL["en"]), [], grounded=False, timings_ms=timings)

        text, valid, invalid = validate_citations(raw, len(hits))
        if invalid:
            log.warning("model cited sources that do not exist", extra={"invalid": invalid})
        return Answer(
            question=question,
            text=text,
            citations=citations_for(hits, valid),
            grounded=bool(valid),
            invalid_citations=invalid,
            timings_ms=timings,
        )
