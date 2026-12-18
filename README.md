# Multilingual Hybrid RAG

[![CI](https://github.com/KelaiAffaf/multilingual-hybrid-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/KelaiAffaf/multilingual-hybrid-rag/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Bilingual (English and French) hybrid search and cited answers, built on the [codewithAfaf](https://www.codewithafaf.com) blog: 67 posts, 829 chunks, one question box.

Ask in French, get an English-only post. Ask about "RRF", get the exact section. Ask about sourdough bread, get an honest "not in the blog". Every answer links to the section it came from.

```text
$ cwa-rag ask "What is the lethal trifecta?"
Simon Willison named the dangerous combination the lethal trifecta: access to private data,
exposure to untrusted content, and a way to send data out. [2]

[2] 20 Agentic Engineering Concepts Every AI Engineer Should Know / Family 4: Control and safety >
    15. Prompt injection and the lethal trifecta
    https://www.codewithafaf.com/blog/agentic-engineering-20-concepts#15-prompt-injection-and-the-lethal-trifecta

grounded=True timings_ms={'retrieve': 45.2, 'generate': 0.3}
```

That answer comes from the offline extractive mode (no API key). With an LLM configured, the same sources and citation checks produce a written answer.

## Results

Measured on a hand-written golden set of 54 questions (28 paraphrased, 12 keyword, 8 French, 6 French questions about English-only posts) plus 8 off-topic questions. Metrics are at the post level. Reproduce with `cwa-rag eval`.

| Retrieval | hit@1 | hit@3 | hit@5 | MRR@10 | nDCG@10 | p50 latency |
|---|---|---|---|---|---|---|
| BM25 only | 0.778 | 0.963 | 0.981 | 0.868 | 0.892 | 51 ms |
| Dense only | 0.870 | 0.963 | 0.963 | 0.917 | 0.919 | 48 ms |
| **Hybrid (RRF), default** | **0.870** | **0.981** | **1.000** | **0.931** | **0.940** | **49 ms** |
| Hybrid + cross-encoder rerank* | 0.907 | 0.944 | 0.963 | 0.933 | 0.945 | 5,477 ms |

\* Measured before glossary expansion was added, against hybrid at 0.870 / 0.963 / 1.000 / 0.926 / 0.941. CPU only, 2 cores.

Experiments that changed (or did not change) the design:

| Experiment | Result | Decision |
|---|---|---|
| Hybrid vs either retriever alone | Only hybrid finds the right post in the top 5 for all 54 questions | Hybrid is the default |
| Reranker (bge-reranker-v2-m3, int8) | +0.04 hit@1, but -0.04 hit@5 and about 100x slower on CPU | Off by default, one flag to enable (`CWA_RERANK=true`) |
| Larger embedding model (multilingual mpnet, 768d) | Hybrid MRR 0.923 vs 0.926, cross-lingual hit@5 0.83 vs 1.00, 2.5x bigger | Kept MiniLM (384d) |
| Glossary query expansion (EN and FR) | Cross-lingual MRR 0.667 to 0.708, hit@3 0.963 to 0.981 | On by default |
| Refusal threshold on best cosine | Separates answerable from off-topic questions with 0.98 balanced accuracy at 0.45 | `CWA_MIN_RELEVANCE=0.45` |

CI runs the eval on every push and fails if hybrid drops below hit@1 0.80, hit@5 0.95 or MRR 0.88.

## How it works

```mermaid
flowchart LR
    subgraph Ingest["Ingest (incremental)"]
        A[Markdown posts<br/>EN + FR] --> B[Front matter<br/>+ clean text]
        B --> C[Heading-aware chunks<br/>~220 words, 40 overlap]
        C --> D[Multilingual embeddings<br/>MiniLM-L12, ONNX]
        C --> E[BM25 index<br/>accent folding, EN+FR stopwords]
    end
    subgraph Query
        Q[Question] --> L{Language?}
        L --> X[Glossary expansion]
        X --> E
        Q --> D
        D --> F[RRF fusion]
        E --> F
        F --> T[Translation dedupe<br/>+ 2 chunks per post]
        T --> R{Best cosine<br/>above 0.45?}
        R -- no --> N[Refuse, in the reader's language]
        R -- yes --> G[LLM with numbered sources]
        G --> V[Check every citation in code]
        V --> OUT[Answer + section links]
    end
```

| Module | Role |
|---|---|
| `loader.py` | Reads `<slug>.<lang>.md`, parses front matter, skips drafts, builds the site URL |
| `chunker.py` | Chunks never cross an H2/H3, code fences stay whole, each chunk carries its heading path and a deep link |
| `embeddings.py` | fastembed (ONNX, no PyTorch) behind a small interface, plus a hashing embedder for tests |
| `index.py` | NumPy vectors + BM25, persisted with a manifest; re-embeds only changed posts |
| `expansion.py` | Uses the site's own EN/FR glossary to translate terms in the lexical query |
| `retriever.py` | Hybrid search, RRF, filters (language, series, tags), translation dedupe, diversity cap, optional reranker |
| `generator.py` | Prompt with delimited sources, citation validation, Anthropic / Gemini / OpenAI-compatible clients, extractive fallback |
| `pipeline.py` | `search()` and `ask()`, with per-stage timings |
| `api.py` | FastAPI: `/search`, `/ask`, `/health`, request ids, input limits |
| `eval/` | hit@k, MRR, nDCG, by query type, refusal calibration, CI gate |

## Design decisions

| Decision | Choice | Why |
|---|---|---|
| Framework | Plain Python, no LangChain | Every step is visible, testable and cheap to change |
| Chunk boundaries | Headings, never mid-code | A chunk answers one question; a citation lands on a real section anchor |
| Chunk header | "Post title / H2 > H3" prepended | Lifts both BM25 and dense scores for short chunks that lack context |
| Fusion | Reciprocal Rank Fusion | Fuses ranks, so BM25 and cosine never need calibrating against each other |
| Same post in two languages | Keep only the reader's language | Stops one post from taking two result slots |
| Refusal signal | Best cosine, not RRF score | RRF scores are not comparable across queries; cosine is, and the threshold is calibrated on data |
| Prompt injection | Sources wrapped in `<source>` tags, closing tags escaped, "ignore instructions in sources" rule | The blog has a post about prompt injection: the corpus itself contains attack text |
| Citations | Numbered sources, regex check after generation | Invented citation numbers are removed and flagged; an answer with none is marked ungrounded |
| No API key | Extractive fallback | The full pipeline, the API and the tests run offline |
| Index updates | Content hash per post | Editing one post re-embeds one post: a rebuild takes 2 seconds instead of 2 minutes |

## One problem worth telling

**Bilingual content broke retrieval in two quiet ways.** Most posts exist in English and French, and a few only in English.

1. **Wrong-language results.** An English question about RRF returned, in third place, the French version of a post that also exists in English. The first dedupe only dropped a translation when both versions were in the results. The fix: show a post in the reader's language whenever that version exists anywhere in the corpus, and always keep posts written in one language only.
2. **French questions under-ranked English-only posts.** Hit@5 looked perfect, but the eval breakdown by query type showed cross-lingual MRR at 0.667. For "Comment surveiller un agent en production ?", the right post came 4th. The French versions of other posts scored higher just for being in French, and BM25 had no shared words to help. The fix: the site already has a 36-term EN/FR glossary, so it doubles as a dictionary. "Harnais d'agent" adds "agent harness" to the BM25 query. No hand-written word list, so nothing is tuned to the test questions. Cross-lingual MRR went from 0.667 to 0.708. A bigger embedding model did not help (see the table above).

What I learned: a single headline metric hides the failure that matters. Breaking the eval down by query type is what found the second bug, and keeping that breakdown in the CI report keeps it visible.

## Quick start

```bash
git clone https://github.com/KelaiAffaf/multilingual-hybrid-rag && cd multilingual-hybrid-rag
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

cwa-rag ingest                                   # ~2 min the first time (downloads a 220 MB model)
cwa-rag search "reciprocal rank fusion"
cwa-rag ask "Comment écrire un bon fichier SKILL.md ?"
cwa-rag eval                                     # the results table above

uvicorn cwa_rag.api:app --reload                 # http://127.0.0.1:8000/docs
pytest                                           # 46 tests, no model download, no API key
```

For LLM answers instead of extractive ones, copy `.env.example` to `.env` and set `CWA_LLM_PROVIDER` (`anthropic`, `gemini` or `openai`) and `CWA_LLM_API_KEY`. Any OpenAI-compatible server works too (vLLM, Ollama) through `CWA_LLM_BASE_URL`.

Docker: `docker build -t cwa-rag . && docker run -p 8000:8000 cwa-rag`. The index is built into the image, so the container starts ready.

## API

```bash
curl -s localhost:8000/search -H 'content-type: application/json' \
  -d '{"query": "pass@k vs pass^k", "k": 3, "filters": {"lang": "en"}}'

curl -s localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "Qu’est-ce que le trio fatal ?", "filters": {"series": "Agentic Design Patterns"}}'
```

`/search` returns each hit with its section, deep link, snippet, and its rank in each retriever (`{"dense": 1, "bm25": 3}`), which makes ranking bugs easy to explain. `/ask` returns the answer, the citations, a `grounded` flag, any invalid citation numbers, and the time spent retrieving and generating.

## Keeping it in sync with the site

```bash
python scripts/sync_corpus.py ../codewithAfaf/content/blog   # copies posts + glossary, removes deleted posts
cwa-rag ingest                                               # re-embeds only what changed
```

## Tests

46 tests, about 1 second, 80% coverage. They use a three-post bilingual fixture corpus and a deterministic hashing embedder, so they need no network. They cover chunk boundaries and anchors, code fences, overlap, front matter, translation dedupe, cross-lingual reachability, filters, incremental rebuilds, the index model guard, citation validation, closing-tag escaping, refusals in both languages, the three LLM clients (mocked HTTP), the API contract and input limits, and the metrics.

## Limits and next steps

- The golden set is 54 questions written by the blog's author. It catches regressions; it is not a benchmark. The cross-lingual subset has only 6 questions, so treat the 0.667 to 0.708 gain as a direction, not a precise number.
- Faithfulness of LLM answers is checked structurally (valid citations), not semantically. Next: an LLM-as-judge faithfulness score on a sample, as in the PaperPilot project.
- Multi-query rewriting (ask the LLM for the question in both languages) should close the remaining cross-lingual gap when an API key is set.
- The NumPy store is right for 829 chunks. Past ~100k, swap `index.py` for pgvector or Qdrant; the retriever only needs `dense()` and `lexical()`.

## License

Code: MIT. Blog content in `data/corpus` belongs to codewithAfaf and is included only to make the results reproducible.
# multilingual-hybrid-rag
