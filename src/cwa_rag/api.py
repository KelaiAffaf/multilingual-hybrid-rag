"""FastAPI service. Run: uvicorn cwa_rag.api:app --reload  (docs at /docs)."""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import asdict
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import get_settings
from .pipeline import RagPipeline
from .retriever import Filters

log = logging.getLogger("cwa_rag.api")


class FilterIn(BaseModel):
    lang: Literal["en", "fr"] | None = None
    series: str | None = None
    tags: list[str] = Field(default_factory=list, max_length=10)

    def to_filters(self) -> Filters:
        return Filters(lang=self.lang, series=self.series, tags=self.tags)


class SearchIn(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    k: int = Field(6, ge=1, le=20)
    mode: Literal["hybrid", "dense", "bm25"] = "hybrid"
    filters: FilterIn = Field(default_factory=FilterIn)


class AskIn(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    k: int = Field(6, ge=1, le=12)
    filters: FilterIn = Field(default_factory=FilterIn)


def create_app(pipeline: RagPipeline | None = None) -> FastAPI:
    app = FastAPI(
        title="codewithAfaf RAG",
        version="1.0.0",
        description="Bilingual (EN/FR) hybrid search and cited answers over the codewithAfaf blog.",
    )
    settings = get_settings()
    app.add_middleware(
        CORSMiddleware, allow_origins=[settings.site_url], allow_methods=["GET", "POST"], allow_headers=["*"]
    )
    state: dict[str, RagPipeline] = {}
    if pipeline is not None:
        state["p"] = pipeline

    def get_pipeline() -> RagPipeline:
        if "p" not in state:
            state["p"] = RagPipeline.from_settings(settings)
        return state["p"]

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
        t0 = time.perf_counter()
        response = await call_next(request)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        response.headers["x-request-id"] = rid
        response.headers["server-timing"] = f"total;dur={ms}"
        log.info(
            "request", extra={"rid": rid, "path": request.url.path, "status": response.status_code, "ms": ms}
        )
        return response

    @app.get("/health")
    def health() -> dict:
        p = get_pipeline()
        m = p.retriever.index.manifest
        return {
            "status": "ok",
            "chunks": len(p.retriever.index.chunks),
            "documents": len(m.get("documents", {})),
            "embedding_model": m.get("embedding_model"),
            "built_at": m.get("built_at"),
        }

    @app.post("/search")
    def search(body: SearchIn) -> dict:
        hits = get_pipeline().search(body.query, body.k, body.filters.to_filters(), body.mode)
        return {
            "query": body.query,
            "results": [
                {
                    "title": h.chunk.title,
                    "section": h.chunk.section,
                    "url": h.chunk.url,
                    "lang": h.chunk.lang,
                    "snippet": h.chunk.text.split("\n\n", 1)[-1][:400],
                    "score": round(h.score, 5),
                    "similarity": round(h.similarity, 4),
                    "ranks": h.ranks,
                }
                for h in hits
            ],
        }

    @app.post("/ask")
    def ask(body: AskIn) -> dict:
        return asdict(get_pipeline().ask(body.question, body.filters.to_filters(), body.k))

    return app


app = create_app()
