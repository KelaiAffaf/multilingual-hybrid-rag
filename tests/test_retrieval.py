import numpy as np
import pytest

from cwa_rag.embeddings import HashingEmbedder
from cwa_rag.index import IndexMismatchError, SearchIndex, build_index
from cwa_rag.retriever import Filters, detect_lang, rrf_fuse
from cwa_rag.text import tokenize


def test_tokenizer_folds_accents_and_drops_stopwords():
    assert tokenize("Les générations augmentées") == ["generation", "augmentee"]
    assert "the" not in tokenize("the agents")


def test_rrf_rewards_agreement():
    fused = rrf_fuse({"a": [1, 2, 3], "b": [2, 1, 4]}, k=60)
    order = sorted(fused, key=lambda i: -fused[i][0])
    assert set(order[:2]) == {1, 2}
    assert fused[2][1] == {"a": 2, "b": 1}


@pytest.mark.parametrize(
    ("text", "lang"),
    [
        ("How do I monitor an agent?", "en"),
        ("Comment surveiller un agent en production ?", "fr"),
        ("Qu'est-ce que le trio fatal ?", "fr"),
        ("MCP vs A2A", "en"),
    ],
)
def test_detect_lang(text, lang):
    assert detect_lang(text) == lang


def test_keyword_query_finds_right_post(pipeline):
    hits = pipeline.search("Reciprocal Rank Fusion BM25", k=3)
    assert hits[0].chunk.slug == "rag-basics"
    assert hits[0].chunk.section == "Hybrid search"


def test_translation_dedupe_returns_reader_language(pipeline):
    en = pipeline.search("retrieval augmented generation passages", k=4)
    assert {h.chunk.lang for h in en if h.chunk.slug == "rag-basics"} == {"en"}
    fr = pipeline.search("Pourquoi la génération augmentée par la recherche ?", k=4)
    assert {h.chunk.lang for h in fr if h.chunk.slug == "rag-basics"} == {"fr"}


def test_english_only_post_still_reachable_from_french(pipeline):
    hits = pipeline.search("Comment se défendre contre l'injection de prompt ?", k=4)
    assert "prompt-injection" in {h.chunk.slug for h in hits}


def test_filters(pipeline):
    hits = pipeline.search("agent", k=5, filters=Filters(tags=["security"]))
    assert hits and all(h.chunk.slug == "prompt-injection" for h in hits)
    hits = pipeline.search("RAG", k=5, filters=Filters(lang="fr"))
    assert hits and all(h.chunk.lang == "fr" for h in hits)
    assert pipeline.search("RAG", filters=Filters(series="nope")) == []


def test_diversity_cap(pipeline):
    pipeline.retriever.max_per_post = 1
    hits = pipeline.search("retrieval hybrid search passages", k=4)
    slugs = [h.chunk.slug for h in hits]
    assert len(slugs) == len(set(slugs))


@pytest.mark.parametrize("mode", ["bm25", "dense", "hybrid"])
def test_every_mode_returns_ranks(pipeline, mode):
    hits = pipeline.search("prompt injection defense", k=3, mode=mode)
    assert hits
    expected = {"bm25", "dense"} if mode == "hybrid" else {mode}
    assert set().union(*(h.ranks for h in hits)) <= expected


def test_incremental_build_reuses_unchanged_docs(docs, embedder, index):
    changed = [
        d if d.doc_id != "prompt-injection.en" else d.__class__(**{**d.__dict__, "content_hash": "new"})
        for d in docs
    ]
    new_index, stats = build_index(changed, embedder, 60, 10, previous=index)
    n_changed = sum(c.doc_id == "prompt-injection.en" for c in new_index.chunks)
    assert stats.embedded == n_changed
    assert stats.reused == len(new_index.chunks) - n_changed
    assert np.allclose(new_index.vectors, index.vectors)


def test_params_change_forces_full_rebuild(docs, embedder, index):
    _, stats = build_index(docs, embedder, 80, 10, previous=index)
    assert stats.reused == 0


def test_save_load_roundtrip_and_model_guard(tmp_path, index):
    index.save(tmp_path)
    loaded = SearchIndex.load(tmp_path, expected_model=index.manifest["embedding_model"])
    assert [c.chunk_id for c in loaded.chunks] == [c.chunk_id for c in index.chunks]
    with pytest.raises(IndexMismatchError):
        SearchIndex.load(tmp_path, expected_model="some-other-model")


def test_hashing_embedder_is_deterministic_and_normalized():
    e = HashingEmbedder()
    a, b = e.embed_query("hello"), e.embed_query("hello")
    assert np.array_equal(a, b)
    assert abs(float(np.linalg.norm(a)) - 1.0) < 1e-5
