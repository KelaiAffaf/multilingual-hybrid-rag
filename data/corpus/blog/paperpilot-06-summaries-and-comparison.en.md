---
title: "Build PaperPilot 06: Cited Summaries and Fair Comparisons"
summary: Query-focused summaries instead of stuffing the whole paper into a prompt, and per-paper retrieval so one long paper cannot dominate a comparison.
date: 2026-11-02
time: 09:50
series: Build PaperPilot
part: 6
tags: RAG, Summarization, LLM, Python
cover: /projects/paperpilot/architecture.jpg
---

> Step 6 of **Build PaperPilot**. Previous: [retrieval and cited answers](/blog/paperpilot-05-retrieval-and-cited-answers).

## Summaries: query-focused, not "stuff everything"

Sending a whole paper to the model works for short ones, but it is expensive, slow and impossible to cite. Instead we ask **five fixed questions** (facets), retrieve the best 4 chunks for each, and answer each in 2 to 4 sentences. Each section keeps its own sources. A last call merges them into a 3-sentence TL;DR.

```python
# paperpilot/prompts.py
FACETS = {
    "Problem and motivation": "What problem does the paper address and why does it matter?",
    "Method": "What is the proposed method or approach? Describe the key components.",
    "Data and experiments": "Which datasets, baselines and evaluation metrics were used?",
    "Key results": "What are the main quantitative results?",
    "Limitations": "What limitations or future work do the authors mention?",
}
```

The documented alternative is **map-reduce**: summarize every chunk, then summarize the summaries. Better coverage, higher cost, weaker citations. Mention both in your README.

```python
# paperpilot/service.py (extract)
def summarize(self, paper_id):
    if paper_id in self._summaries:          # summaries never change: cache them
        return self._summaries[paper_id]

    def facet(item):
        name, question = item
        hits = self.store.search(question, k=4, paper_ids=[paper_id])
        user = f"CONTEXT:\n{format_context(hits)}\n\nQUESTION: {question}\nAnswer in 2-4 sentences."
        text = llm.complete(SYSTEM, user, max_tokens=500)
        _, invalid = parse_citations(text, hits)
        return {"name": name, "text": text, "sources": hits, "invalid_citations": invalid}

    with ThreadPoolExecutor(max_workers=3) as pool:   # faster, still gentle on rate limits
        sections = list(pool.map(facet, FACETS.items()))
    digest = "\n\n".join(f"{s['name']}: {s['text']}" for s in sections)
    tldr = llm.complete("Write a 3-sentence TL;DR of a research paper from these notes. "
                        "Do not include citation numbers.", digest, max_tokens=300)
    out = {"paper_id": paper_id, "tldr": tldr, "sections": sections}
    self._summaries[paper_id] = out
    return out
```

Two improvements over a naive version: the 5 facet calls run **3 at a time**, and summaries are **cached**, because a paper's summary never changes. On the public demo, a cached summary costs nothing.

## Comparison: retrieve per paper, then synthesize

If you search all papers at once, the paper with the most matching text dominates and the comparison is lopsided. So for every aspect, we retrieve **k chunks from each paper separately**, merge and de-duplicate them, number them, and ask for a markdown table with citations inside the cells.

```python
def compare(self, paper_ids, aspects):
    found = {}
    for aspect in aspects:
        for pid in paper_ids:                 # per-paper retrieval = fair comparison
            for h in self.store.search(aspect, k=3, paper_ids=[pid]):
                found[h["id"]] = h            # the dict removes duplicates
    hits = list(found.values())
    titles = sorted({h["meta"]["title"] for h in hits})
    user = (f"CONTEXT:\n{format_context(hits)}\n\nPAPERS: {'; '.join(titles)}\n"
            f"ASPECTS: {', '.join(aspects)}\nProduce the comparison.")
    answer = llm.complete(COMPARE_SYSTEM, user, max_tokens=1800)
    _, invalid = parse_citations(answer, hits)
    return {"answer": answer, "sources": hits, "invalid_citations": invalid}
```

`COMPARE_SYSTEM` adds to the base rules: one row per aspect, one column per paper, "Not stated" when a paper's passages don't cover an aspect, then 2 to 3 sentences on the key differences.

> **Checkpoint 6.** `pp = PaperPilot(); pp.add_pdf(...)` for two papers, then `pp.summarize(pid)` and `pp.compare([pid1, pid2], ["method", "datasets", "results"])`. Verify **five claims** by hand against the PDFs. If a claim is wrong, look at the cited passage: was it retrieved badly, or did the model misread it? Those are different bugs with different fixes.

### What you learned

- Query-focused summarization stays cited and works for long papers.
- Per-paper retrieval keeps comparisons fair.
- Caching and limited concurrency control cost and rate limits.

**Go deeper:** separating retrieval bugs from generation bugs is the core skill of [Evals for LLM Apps](/courses/evals-for-llm-apps).

## Next step

**Step 7: [API, UI and robustness](/blog/paperpilot-07-api-ui-and-robustness).** We expose the engine as a REST API and a web UI, and handle everything that can go wrong.
