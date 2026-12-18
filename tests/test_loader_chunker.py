from cwa_rag.chunker import chunk_document, clean_inline, pack_blocks, split_sections
from cwa_rag.loader import parse_front_matter, post_url, slugify


def test_front_matter_strips_quotes_and_returns_body():
    meta, body = parse_front_matter('---\ntitle: "A: B"\ntags: x, y\n---\n\nHello')
    assert meta == {"title": "A: B", "tags": "x, y"}
    assert body.strip() == "Hello"


def test_slugify_matches_site_anchor_rule():
    assert slugify("Step 4: Four types of prompt injection") == "step-4-four-types-of-prompt-injection"
    assert slugify("L’injection de prompt et le trio fatal") == "l-injection-de-prompt-et-le-trio-fatal"


def test_post_url_uses_language_prefix():
    assert post_url("https://x.com/", "a", "en") == "https://x.com/blog/a"
    assert post_url("https://x.com", "a", "fr") == "https://x.com/fr/blog/a"


def test_loader_skips_drafts_and_reads_metadata(docs):
    ids = {d.doc_id for d in docs}
    assert "draft-post.en" not in ids
    rag = next(d for d in docs if d.doc_id == "rag-basics.en")
    assert rag.series == "RAG Series" and rag.part == 1
    assert rag.tags == ("RAG", "Retrieval")


def test_chunks_never_cross_headings_and_link_to_section(docs):
    doc = next(d for d in docs if d.doc_id == "rag-basics.en")
    chunks = chunk_document(doc, max_words=500, overlap_words=0)
    sections = [c.section for c in chunks]
    assert sections == ["Why retrieve first", "Hybrid search"]
    assert chunks[1].url.endswith("/blog/rag-basics#hybrid-search")
    assert chunks[0].text.startswith("RAG Basics: Retrieval Before Generation / Why retrieve first")


def test_code_fence_is_kept_whole():
    body = "## S\n\nIntro text.\n\n```python\nx = 1\n\ny = 2\n```\n\nAfter."
    blocks = split_sections(body)[0].blocks
    assert "```python\nx = 1\n\ny = 2\n```" in blocks


def test_h3_gets_breadcrumb_under_h2():
    secs = split_sections("## Parent\n\na b c\n\n### Child\n\nd e f")
    assert [s.path for s in secs] == [["Parent"], ["Parent", "Child"]]


def test_packing_respects_budget_and_overlaps():
    blocks = [" ".join(f"w{i}_{j}" for j in range(30)) for i in range(5)]
    chunks = pack_blocks(blocks, max_words=70, overlap_words=35)
    assert all(len(c.split()) <= 70 for c in chunks)
    # The last block of one chunk opens the next one.
    assert chunks[0].split("\n\n")[-1] == chunks[1].split("\n\n")[0]


def test_long_paragraph_is_split_on_sentences():
    para = " ".join(f"Sentence number {i} is here." for i in range(60))
    chunks = pack_blocks([para], max_words=50, overlap_words=0)
    assert len(chunks) > 1
    assert all(c.endswith(".") for c in chunks)


def test_clean_inline_removes_markup():
    assert (
        clean_inline("See **this** [link](http://a) and ![alt](x.png) <b>x</b>") == "See this link and alt x"
    )
