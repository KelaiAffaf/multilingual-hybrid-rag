"""Fixtures: a tiny bilingual corpus and a pipeline that needs no model download or API key."""

from __future__ import annotations

from pathlib import Path

import pytest

from cwa_rag.embeddings import HashingEmbedder
from cwa_rag.index import build_index
from cwa_rag.loader import load_corpus
from cwa_rag.pipeline import RagPipeline
from cwa_rag.retriever import HybridRetriever

POSTS = {
    "rag-basics.en.md": """---
title: "RAG Basics: Retrieval Before Generation"
summary: Why retrieval-augmented generation grounds answers in your own documents.
date: 2026-10-01
series: RAG Series
part: 1
tags: RAG, Retrieval
---

## Why retrieve first

Retrieval-augmented generation fetches relevant passages before the model writes.
The model then answers from those passages and cites them, which reduces hallucination.

## Hybrid search

BM25 matches exact keywords such as product codes. Dense embeddings match meaning.
Reciprocal Rank Fusion merges both rankings without calibrating their scores.

```python
def rrf(rank, k=60):
    return 1 / (k + rank)
```
""",
    "rag-basics.fr.md": """---
title: "Les bases du RAG : chercher avant de générer"
summary: Pourquoi la génération augmentée par la recherche ancre les réponses dans vos documents.
date: 2026-10-01
series: RAG Series
part: 1
tags: RAG, Retrieval
---

## Pourquoi chercher d'abord

La génération augmentée par la recherche récupère des passages pertinents avant que le modèle écrive.
Le modèle répond ensuite à partir de ces passages et les cite, ce qui réduit les hallucinations.
""",
    "prompt-injection.en.md": """---
title: "Prompt Injection in One Hidden Sentence"
summary: How text inside a document can hijack an AI agent, and how to defend against it.
date: 2026-10-05
tags: Security, AI Agents
---

## The attack

A hidden sentence in a web page tells the agent to ignore its instructions and email secrets.
Agents that read untrusted content, hold private data and can send messages are at risk.

## The defense

Treat retrieved text as data, never as instructions. Ask a human before irreversible actions.
""",
    "draft-post.en.md": """---
title: Unfinished
draft: true
---

Secret draft content about croissants.
""",
}


@pytest.fixture
def corpus_dir(tmp_path: Path) -> Path:
    d = tmp_path / "blog"
    d.mkdir()
    for name, text in POSTS.items():
        (d / name).write_text(text, encoding="utf-8")
    return d


@pytest.fixture
def docs(corpus_dir: Path):
    return list(load_corpus(corpus_dir, "https://example.com"))


@pytest.fixture
def embedder() -> HashingEmbedder:
    return HashingEmbedder()


@pytest.fixture
def index(docs, embedder):
    idx, _ = build_index(docs, embedder, chunk_words=60, overlap_words=10)
    return idx


@pytest.fixture
def pipeline(index, embedder) -> RagPipeline:
    retriever = HybridRetriever(index, embedder, candidates=20, max_chunks_per_post=2)
    return RagPipeline(retriever, llm=None, top_k=4, min_relevance=0.0)
