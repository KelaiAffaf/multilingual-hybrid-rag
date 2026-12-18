---
title: "Build PaperPilot 02: Parse Research PDFs Into Clean, Labeled Text"
summary: Two-column layouts, hyphenated line breaks and reference lists ruin retrieval. We turn PDFs into clean paragraphs tagged with section and page, and stop before the bibliography.
date: 2026-11-02
time: 09:10
series: Build PaperPilot
part: 2
tags: RAG, PDF, Python, Data Engineering
cover: /projects/paperpilot/chunking.jpg
---

> Step 2 of **Build PaperPilot**. Previous: [plan and setup](/blog/paperpilot-01-plan-and-setup).

## Why this step matters more than people expect

If parsing is sloppy, no clever retrieval will save the answers. Research papers are hard: two columns, headers and footers, words hyphenated across lines, equations, and a reference list full of other papers' titles that pollutes search results.

We use **PyMuPDF**, which returns text *blocks* with their positions. With `sort=True`, blocks come back in reading order, which fixes most two-column problems.

## What the code does

1. Computes a **content hash** of the file as the paper ID, so uploading the same PDF twice never duplicates data.
2. Guesses the title from the PDF metadata, falling back to the first long text block.
3. Reads text blocks page by page, in reading order.
4. **Cleans** each block: joins words hyphenated at a line break, removes line breaks, collapses spaces.
5. Detects headings such as Abstract, Introduction, Methods, Results, and tracks the **current section**.
6. **Stops at References**, so bibliography text never gets indexed.

```python
# paperpilot/ingest.py (part 1)
import hashlib
import re
from pathlib import Path

import pymupdf

HEADING = re.compile(
    r"^\s*(\d+(\.\d+)*\.?\s+)?(abstract|introduction|related work|background|"
    r"methods?|methodology|approach|model architecture|experiments?|results|discussion|limitations|"
    r"conclusions?|references|bibliography)\s*$",
    re.I,
)
STOP_SECTIONS = {"References", "Bibliography"}


def file_id(path: str) -> str:
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()[:12]


def clean(text: str) -> str:
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # join words hyphenated at a line break
    text = re.sub(r"\s*\n\s*", " ", text)          # line breaks become spaces
    return re.sub(r"\s{2,}", " ", text).strip()


def parse_pdf(path: str):
    """Return (paper_id, title, [(paragraph_text, section, page_number), ...])."""
    with pymupdf.open(path) as doc:
        pid, title = file_id(path), guess_title(doc, path)
        paragraphs, section, done = [], "Front Matter", False
        for pno, page in enumerate(doc, start=1):
            for blk in page.get_text("blocks", sort=True):
                txt, kind = blk[4], blk[6]
                if kind != 0:              # 0 = text block, 1 = image block
                    continue
                txt = clean(txt)
                m = HEADING.match(txt)
                if m:
                    section = m.group(3).title()
                    if section in STOP_SECTIONS:
                        done = True
                        break
                    continue
                if len(txt) >= 25:         # drop page numbers and stray labels
                    paragraphs.append((txt, section, pno))
            if done:
                break
    return pid, title, paragraphs
```

`guess_title` is in the [full file](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/ingest.py). It also skips arXiv's sidebar stamp ("arXiv:1706.03762v7 …"), a detail you only discover by testing on real papers.

## Known limitations (say them out loud in interviews)

- Headings are detected with a regex, so unusual headings are missed.
- Titles are a heuristic.
- Equations and tables come out as messy text.
- A real hyphenated word split across lines ("state-of-\nthe-art") gets joined wrongly.
- **Scanned PDFs have no text layer at all.** Step 6 handles this with a clear error.

Write these in your README, with "OCR and layout-aware parsing (GROBID, pymupdf4llm)" as future work. Knowing your limits reads as seniority.

## Test it without any PDF on disk

Our tests create a small PDF with headings on the fly, so they run anywhere, including CI:

```python
# tests/test_ingest.py (extract)
def test_parse_real_pdf_sections_and_no_references(tmp_path):
    path = tmp_path / "paper.pdf"
    make_paper(str(path))                  # helper that writes a 2-page PDF with headings
    pid, title, paras = parse_pdf(str(path))
    sections = {s for _, s, _ in paras}
    assert {"Abstract", "Introduction", "Methods", "Results"} <= sections
    assert not any("cited paper about something" in t for t, _, _ in paras)
```

> **Checkpoint 2.** Download 5 open-access papers from arXiv (for example *Attention Is All You Need*, *BERT*, the RAG paper, *LoRA*, *Lost in the Middle*). Run `pid, title, paras = parse_pdf("data/papers/yourpaper.pdf")`, print the title, the first 5 paragraphs and the set of sections. You should see sensible sections and **no reference-list text**. Adjust the regex until all 5 look right.

### What you learned

- Parsing quality limits everything after it.
- A content hash makes ingestion idempotent.
- Tracking the current section and page now is what makes citations possible later.

**Go deeper:** reading logs and stack traces will save you hours here: see [Les logs parlent](/blog/learn-to-read-logs).

## Next step

**Step 3: [chunking](/blog/paperpilot-03-chunking).** We split paragraphs into retrieval-sized passages without losing meaning.
