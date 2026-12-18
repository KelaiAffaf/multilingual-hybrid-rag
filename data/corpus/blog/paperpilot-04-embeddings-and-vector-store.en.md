---
title: "Build PaperPilot 04: Embeddings and a Vector Store You Understand"
summary: Turn chunks into normalized vectors with bge-small, add the query prefix most people forget, and build a tiny persistent vector store with per-paper filtering.
date: 2026-11-02
time: 09:30
series: Build PaperPilot
part: 4
tags: RAG, Embeddings, Vector Search, Python
cover: /projects/paperpilot/architecture.jpg
---

> Step 4 of **Build PaperPilot**. Previous: [chunking](/blog/paperpilot-03-chunking).

## The concept

An **embedding model** maps text to a list of numbers (here 384 of them) so that passages with similar meaning end up close together. "How does the model avoid overfitting?" lands near a chunk about dropout and regularization, even though they share almost no words. Keyword search cannot do that. See [embedding](/glossary/embedding).

[Cosine similarity](/glossary/cosine-similarity) measures how close two vectors are: 1.0 means the same direction, 0 means unrelated. If you **normalize** vectors to length 1, cosine similarity is just a dot product, which is fast.

## Details that matter

- **Normalize** every vector.
- BGE models are trained with a **query prefix**: add it to questions, **not** to documents. Forgetting it silently hurts retrieval.
- Store metadata (paper, title, section, page) next to each vector: it enables filtering and citations.
- Make writes **idempotent**: indexing the same chunk twice changes nothing.

## Embeddings without PyTorch

We use the same model as the build guide, `BAAI/bge-small-en-v1.5`, through **fastembed**, which runs it with ONNX. No PyTorch, so the whole app fits on a free 512 MB server.

```python
# paperpilot/embed.py
import numpy as np

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
_model = None


def _normalize(m):
    return m / np.clip(np.linalg.norm(m, axis=1, keepdims=True), 1e-12, None)


def _fastembed():
    global _model
    if _model is None:            # lazy-load: the first call downloads ~130 MB once
        from fastembed import TextEmbedding
        _model = TextEmbedding(settings.embed_model, cache_dir=settings.model_dir)
    return _model


def embed_docs(texts):
    vecs = np.array(list(_fastembed().embed(texts, batch_size=32)), dtype=np.float32)
    return _normalize(vecs)


def embed_query(q):
    return embed_docs([QUERY_PREFIX + q])[0]
```

The real file also has a tiny "hash" embedder used only in tests, so tests never download a model.

## A vector store in 60 lines

For a few dozen papers, a NumPy matrix is enough: one row per chunk, saved to disk. The interface matches what you would get from ChromaDB, so you can swap later. A [vector database](/glossary/vector-database) becomes worth it at hundreds of thousands of chunks.

```python
# paperpilot/store.py (extract)
class PaperStore:
    def add_chunks(self, chunks):
        vecs = embed_docs([c.text for c in chunks])
        with self.lock:
            ids = {c["chunk_id"] for c in self.chunks}
            keep = [i for i, c in enumerate(chunks) if c.chunk_id not in ids]   # idempotent
            self.chunks += [asdict(chunks[i]) for i in keep]
            new = vecs[keep]
            self.vectors = new if self.vectors.size == 0 else np.vstack([self.vectors, new])
            self._save()

    def search(self, query, k=6, paper_ids=None):
        if not self.chunks:
            return []
        scores = self.vectors @ embed_query(query)        # cosine similarity
        idx = [i for i in range(len(self.chunks))
               if not paper_ids or self.chunks[i]["paper_id"] in paper_ids]
        idx.sort(key=lambda i: -scores[i])
        return [self._hit(self.chunks[i], scores[i]) for i in idx[:k]]
```

`_hit` returns `{"id", "text", "meta": {paper_id, title, section, page}, "score"}`. Everything later uses this shape. See [store.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/store.py) for `_save`, `_load`, `list_papers` and `delete_paper`.

> **Scaling path.** Interviewers will ask "what about a million chunks?". Answer: a managed vector database (pgvector, Qdrant) with an approximate index (HNSW), batched embedding jobs, and per-tenant filters. Same interface, different `store.py`.

> **Checkpoint 4.** Index two papers, then run `PaperStore().search("what dataset was used for evaluation?", k=3)`. The three passages should really be about evaluation data, with scores around 0.45 to 0.8. Add `paper_ids=[one_id]` and check results come only from that paper. Restart Python and search again: results should persist.

### What you learned

- Embeddings turn meaning into geometry; cosine similarity measures closeness.
- The BGE query prefix goes on questions only.
- A simple store with metadata filtering is enough to start, and easy to swap.

**Go deeper:** embeddings and vector search are core modules of [Build LLM Apps with RAG](/courses/llm-apps-with-rag). For a non-technical explanation, see [How the heck do embeddings work?](/how-it-works/embeddings).

## Next step

**Step 5: [retrieval and cited answers](/blog/paperpilot-05-retrieval-and-cited-answers).** We fetch the right evidence, and get answers that cite it or honestly say "not found".
