from cwa_rag.expansion import GlossaryExpander

PAIRS = [
    ("Agent harness", "Harnais d’agent (harness)"),
    ("Hybrid search", "Recherche hybride"),
    ("Token", "Token"),
]


def test_expands_french_term_to_english():
    g = GlossaryExpander(PAIRS)
    assert g.expand("Qu'est-ce qu'un harnais d'agent ?").endswith("agent harness")


def test_expands_english_term_to_french_and_ignores_identical_terms():
    g = GlossaryExpander(PAIRS)
    assert g.expand("what is hybrid search").endswith("recherche hybride")
    assert g.expand("count the token") == "count the token"


def test_matches_whole_words_only():
    g = GlossaryExpander([("Token", "Jeton")])
    assert g.expand("tokenizer speed") == "tokenizer speed"


def test_expansion_helps_bm25_cross_lingual(pipeline):
    pipeline.retriever.expander = GlossaryExpander([("Prompt injection", "Injection de prompt")])
    hits = pipeline.search("injection de prompt", k=3, mode="bm25")
    assert hits and hits[0].chunk.slug == "prompt-injection"
