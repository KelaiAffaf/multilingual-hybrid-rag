"""Core data types shared by every stage of the pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Document:
    """One blog post in one language."""

    doc_id: str  # "<slug>.<lang>"
    slug: str
    lang: str
    title: str
    summary: str
    date: str
    tags: tuple[str, ...]
    series: str | None
    part: int | None
    url: str
    body: str
    content_hash: str


@dataclass(frozen=True)
class Chunk:
    """A retrievable passage. `text` is what we embed and index; it carries the
    heading path so a chunk still makes sense when read on its own."""

    chunk_id: str  # "<doc_id>#<n>"
    doc_id: str
    slug: str
    lang: str
    title: str
    section: str  # "H2 > H3" breadcrumb, empty for the intro
    url: str  # deep link to the section anchor
    text: str
    series: str | None = None
    tags: tuple[str, ...] = ()
    date: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["tags"] = list(self.tags)
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Chunk:
        d = dict(d)
        d["tags"] = tuple(d.get("tags", ()))
        return cls(**d)


@dataclass
class Hit:
    chunk: Chunk
    score: float  # final ranking score (RRF or reranker); comparable within one query only
    similarity: float = 0.0  # cosine to the query; calibrated enough for a refusal threshold
    # Per-retriever ranks, kept for debugging and the eval ablation report.
    ranks: dict[str, int] = field(default_factory=dict)


@dataclass
class Citation:
    n: int
    title: str
    section: str
    url: str
    lang: str


@dataclass
class Answer:
    question: str
    text: str
    citations: list[Citation]
    grounded: bool  # False when the model refused or every citation was invalid
    invalid_citations: list[int] = field(default_factory=list)
    timings_ms: dict[str, float] = field(default_factory=dict)
