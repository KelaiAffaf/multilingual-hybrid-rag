---
title: "Build PaperPilot 08: Evaluate Retrieval and Answers, Then Improve With Evidence"
summary: A golden question set, hit@k and MRR for retrieval, LLM-judged faithfulness and correct refusals for answers, then hybrid search and reranking measured one change at a time.
date: 2026-11-02
time: 10:10
series: Build PaperPilot
part: 8
tags: Evals, RAG, Retrieval, Python
cover: /projects/paperpilot/evaluation.jpg
---

> Step 8 of **Build PaperPilot**. Previous: [API, UI and robustness](/blog/paperpilot-07-api-ui-and-robustness).

This is the step that impresses senior engineers most. [Evals](/glossary/evals) turn "it seems to work" into numbers you can improve.

![Measure retrieval and answers separately, then run experiments one change at a time](/projects/paperpilot/evaluation.svg)

Two questions need separate answers, because they fail for different reasons:

- **Retrieval quality:** did the right passage come back? Metrics: **hit@k** (is a relevant chunk in the top k?) and **MRR** (mean reciprocal rank: rewards ranking the right chunk higher).
- **Answer quality:** is the answer **faithful** to the retrieved text (no unsupported claims), and does the system correctly say "not found" for questions the paper doesn't answer?

## 1. Build a golden set (30 to 50 questions)

Pick 5 papers. For each, write 6 to 10 questions you can answer from the paper and copy one or two **distinctive phrases** from the passage that answers it (the "evidence"). Add 5 to 10 **unanswerable** questions, like "What GPU did they train on?" when the paper never says. Get paper IDs from `GET /papers`.

```text
{"question": "Which optimizer was used?", "paper_id": "a1b2c3d4e5f6", "evidence": ["Adam"], "answerable": true}
{"question": "Which dataset?", "paper_id": "a1b2c3d4e5f6", "evidence": ["WMT 2014"], "answerable": true}
{"question": "How many A100 GPUs?", "paper_id": "a1b2c3d4e5f6", "evidence": [], "answerable": false}
```

## 2. Measure

```python
# eval/run_eval.py (extract)
def retrieval_eval(k=None, hybrid=False):
    k, store = k or settings.top_k, PaperStore()
    rows = [e for e in load() if e["answerable"]]
    hits_k, rr = 0, 0.0
    for ex in rows:
        hits = retrieve(store, ex, k, hybrid)
        rank = next((i for i, h in enumerate(hits, 1)
                     if any(p.lower() in h["text"].lower() for p in ex["evidence"])), None)
        if rank:
            hits_k += 1
            rr += 1 / rank
    print(f"retrieval  n={len(rows)}  hit@{k}={hits_k / len(rows):.2f}  MRR={rr / len(rows):.2f}")
```

For answers, a second model call acts as a strict fact-checker (an "LLM judge") and returns `{"supported": true|false}`. Unanswerable questions pass only if the answer contains the exact fallback sentence. See [run_eval.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/eval/run_eval.py).

```bash
python -m eval.run_eval --retrieval        # free: no LLM calls
python -m eval.run_eval                    # adds faithfulness and refusals
```

## 3. Experiment, one change at a time

Keep a results table in your README with **your own measured numbers**:

| Experiment | hit@6 | MRR | Faithful | Latency | Takeaway |
|---|---|---|---|---|---|
| Baseline (220 words, bge-small) | | | | | |
| Chunk size 120 / 400 | | | | | |
| Overlap 0 / 40 / 80 | | | | | |
| k = 3 / 6 / 10 | | | | | |
| + Hybrid BM25 + vectors | | | | | |
| + Cross-encoder reranking | | | | | |

## Upgrade 1: hybrid search

Vector search is great at meaning but can miss exact tokens: model names, dataset names, acronyms. **BM25** is classic keyword ranking that nails those. [Hybrid search](/glossary/hybrid-search) merges both rankings with **Reciprocal Rank Fusion**: each result earns 1 / (60 + rank) from every list it appears in.

```python
# paperpilot/hybrid.py
def rrf(rank_lists, k=60):
    scores = {}
    for ranks in rank_lists:
        for pos, doc_id in enumerate(ranks, 1):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + pos)
    return sorted(scores, key=scores.get, reverse=True)


def hybrid_search(store, query, paper_ids=None, k=6):
    docs = store.get_chunks(paper_ids)
    bm25 = BM25Okapi([d["text"].lower().split() for d in docs])
    sc = bm25.get_scores(query.lower().split())
    bm_rank = [docs[i]["id"] for i in sorted(range(len(docs)), key=lambda i: -sc[i])[:20]]
    vec_hits = store.search(query, k=20, paper_ids=paper_ids)
    by_id = {d["id"]: d for d in docs} | {h["id"]: h for h in vec_hits}
    return [by_id[i] for i in rrf([bm_rank, [h["id"] for h in vec_hits]])[:k]]
```

Run `python -m eval.run_eval --retrieval --hybrid` and compare with the baseline.

## Upgrade 2: reranking

Embedding search compares the query and a passage *separately*. A **cross-encoder** reads them *together* and scores relevance much more accurately, but slowly, so use it on a shortlist: retrieve 20, rerank, keep 5. See [reranking](/glossary/reranking). It needs a heavier model, so we leave it out of the free demo and document it as the next upgrade.

## Be honest about the limits

A 40-question set you wrote yourself is small and may favor easy phrasing. Say so in the README, and say how you would improve it: more papers, questions written by someone else, adversarial questions. An LLM judge is imperfect too: check 10 of its verdicts by hand.

> **Checkpoint 8.** You have a golden set, a baseline row, and at least two experiments with a written conclusion, such as "chunk size 400 lowered MRR because chunks mixed unrelated topics".

### What you learned

- Evaluate retrieval and generation separately.
- hit@k and MRR are free to compute and catch most problems.
- Improve one thing at a time, and keep the numbers.

**Go deeper:** the whole method, with judges, regression tests and dashboards, is [Evals for LLM Apps](/courses/evals-for-llm-apps).

## Next step

**Step 9: [tests, CI, Docker and deployment](/blog/paperpilot-09-ship-it).** Anyone can clone, run and trust your project, and see it live.
