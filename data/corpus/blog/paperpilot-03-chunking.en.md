---
title: "Build PaperPilot 03: Chunking That Respects Sections"
summary: Too big and retrieval gets vague, too small and chunks lose context. We pack paragraphs into ~220-word chunks with a 40-word overlap, never crossing a section boundary.
date: 2026-11-02
time: 09:20
series: Build PaperPilot
part: 3
tags: RAG, Chunking, Python
cover: /projects/paperpilot/chunking.jpg
---

> Step 3 of **Build PaperPilot**. Previous: [parse PDFs](/blog/paperpilot-02-parse-pdfs).

## The concept

An [embedding](/glossary/embedding) represents one passage as one vector. A chunk that is too large blurs several ideas together and retrieval gets vague. A chunk that is too small loses the context needed to be useful. Research papers behave well at roughly **150 to 300 words**.

We also add a **40-word overlap** between neighboring chunks, so a sentence that straddles a boundary still appears whole in at least one chunk. This is [chunking](/glossary/chunking), and it is one of the settings with the biggest impact on quality.

![Section-aware chunking: references skipped, overlap within a section only](/projects/paperpilot/chunking.svg)

## Rules our chunker follows

- **Never cross a section boundary.** A chunk from Methods should not contain half of Results.
- Pack whole paragraphs until the word budget is reached; hard-split only paragraphs longer than the budget.
- Carry an overlap tail into the next chunk *within* a section, not across sections.
- Record the **page** where each chunk starts and its **section**: they power the citations.
- Drop tiny leftovers (under 30 words) that mean nothing on their own.

```python
# paperpilot/ingest.py (part 2)
@dataclass
class Chunk:
    chunk_id: str
    paper_id: str
    title: str
    section: str
    page: int
    text: str


def chunk(paragraphs, pid, title, target=None, overlap=None) -> list[Chunk]:
    target = target or settings.chunk_words
    overlap = settings.chunk_overlap if overlap is None else overlap
    chunks, buf = [], []
    new, page, section = 0, None, None

    def flush(keep_tail=True):
        nonlocal buf, new, page
        if new > 0 and len(buf) >= 30:   # 'new' avoids emitting a chunk made only of overlap
            chunks.append(Chunk(f"{pid}-{len(chunks)}", pid, title, section, page, " ".join(buf)))
        buf = buf[-overlap:] if keep_tail and overlap else []
        new, page = 0, None

    for txt, sec, pno in paragraphs:
        if sec != section:                # new section: close the chunk, no overlap across sections
            flush(keep_tail=False)
            section = sec
        words = txt.split()
        for i in range(0, len(words), target):
            piece = words[i : i + target]
            if buf and len(buf) + len(piece) > target:
                flush()
            if page is None:
                page = pno
            buf.extend(piece)
            new += len(piece)
    flush(keep_tail=False)
    return chunks


def ingest_pdf(path: str) -> list[Chunk]:
    pid, title, paragraphs = parse_pdf(path)
    return chunk(paragraphs, pid, title)
```

Why the `new` counter? Without it, after a flush the buffer still holds the 40-word overlap, and the final flush could emit a "chunk" made only of text you already indexed.

## Tests that pin the behavior

```python
def test_chunks_never_cross_sections_and_respect_budget():
    paras = [("word " * 300, "Introduction", 1), ("word " * 100, "Methods", 2)]
    chunks = chunk(paras, "p1", "Title", target=220, overlap=40)
    assert {c.section for c in chunks} == {"Introduction", "Methods"}
    assert all(len(c.text.split()) <= 300 for c in chunks)


def test_overlap_is_carried_within_a_section():
    words = [f"w{i}" for i in range(400)]
    out = chunk([(" ".join(words), "Methods", 1)], "p", "T", target=200, overlap=40)
    assert out[1].text.split()[:40] == out[0].text.split()[-40:]
```

> **Checkpoint 3.** Chunk a real paper and print the number of chunks (typically 40 to 120 for a conference paper), the average words per chunk (close to 200), and three random chunks. Read them: each should make sense on its own. If chunks stop mid-thought, revisit paragraph handling.

### What you learned

- Chunk size is a trade-off between precision and context. You will measure it in step 8.
- Overlap protects facts that sit on a boundary.
- Section and page metadata are stored now, for citations later.

**Go deeper:** chunking strategies, including semantic chunking, are covered in [Build LLM Apps with RAG](/courses/llm-apps-with-rag).

## Next step

**Step 4: [embeddings and the vector store](/blog/paperpilot-04-embeddings-and-vector-store).** We make chunks searchable by meaning.
