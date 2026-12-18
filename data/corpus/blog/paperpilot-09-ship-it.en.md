---
title: "Build PaperPilot 09: Tests, CI, Docker, a Live Demo, and a README That Gets You Hired"
summary: Unit tests that need no API key, GitHub Actions, a Docker image, a free Render deployment with demo limits, and the README, resume bullets and interview answers that present the project well.
date: 2026-11-02
time: 10:20
series: Build PaperPilot
part: 9
tags: Testing, CI, Docker, Deployment, Career
cover: /projects/paperpilot/architecture.jpg
---

> The final step of **Build PaperPilot**. Previous: [evaluation](/blog/paperpilot-08-evaluation).

## Tests that need no API key

Test the pure logic: cleaning, chunking, citations, the store. LLM calls and embeddings are slow and non-deterministic, so we test those through the evaluation harness, and **fake** them in unit tests. Our `conftest.py` switches to a tiny hash embedder, and tests replace `llm.complete` with a function that returns a fixed answer.

```python
# tests/test_service.py (extract)
def test_ask_cites_and_flags_invalid_citations(pp):          # fake LLM answers "... [1]. Also see [9]."
    res = pp.ask("What dropout rate is applied to every sub-layer?")
    assert res["sources"] and res["invalid_citations"] == [9]


def test_summary_has_five_facets_and_is_cached(pp):
    s1 = pp.summarize(pp.a["paper_id"])
    n = len(pp.calls)
    s2 = pp.summarize(pp.a["paper_id"])
    assert len(s1["sections"]) == 5 and s1 is s2 and len(pp.calls) == n
```

The repo has 21 tests, including the full API flow with a generated PDF and the demo limits. Run `pytest -q`.

## Continuous integration

```yaml
# .github/workflows/paperpilot.yml
name: paperpilot
on:
  push:
    paths: ["projects/paperpilot/**"]
jobs:
  test:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: projects/paperpilot
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt pytest
      - run: pytest -q
```

## Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python -c "from paperpilot.embed import embed_query; embed_query('warm up')"
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Downloading the model at build time makes the first question fast. `docker compose up --build` runs it with your `.env`.

## Deploy a public demo for free

The live demo on this site runs on **Render's free plan**, as a second service in the same `render.yaml` as the website:

```yaml
  - type: web
    name: codewithafaf-paperpilot
    runtime: python
    plan: free
    rootDir: projects/paperpilot
    buildCommand: pip install -r requirements.txt && python -m paperpilot.build_demo
    startCommand: uvicorn api:app --host 0.0.0.0 --port $PORT
    healthCheckPath: /health
    envVars:
      - key: DEMO_MODE
        value: "true"
      - key: GEMINI_API_KEY
        sync: false          # paste it in the dashboard, never in git
```

`build_demo` downloads five open-access arXiv papers **at build time** (PDFs are never committed) and indexes them. With `DEMO_MODE=true`, uploads are off and requests are limited. Free services sleep when idle, so the first request after a pause takes about a minute.

**Protect your wallet.** A public demo with your key can be abused: keep upload limits, per-user caps, and a spend limit or free-tier key. Only index papers you are allowed to use.

## Present it like a professional

**README structure that works:**

1. Title, one-line pitch, demo GIF (60 to 90 seconds: ask, cite, compare).
2. Why it exists, in two sentences.
3. The architecture diagram and a short explanation.
4. Features and a quick start in under 5 commands.
5. **The evaluation table with your real numbers.**
6. Design decisions and trade-offs.
7. Limitations and future work.
8. Tech stack, layout, tests, license.

**Resume bullets** (replace [X] with numbers you measured):

- Built PaperPilot, a RAG research assistant (Python, FastAPI, fastembed, React) that answers questions with validated citations, summarizes papers and compares findings across papers.
- Designed section-aware chunking and per-paper filtered retrieval; improved hit@6 from [X] to [Y] with hybrid search, measured on a [N]-question golden set.
- Implemented citation validation and a not-found fallback; reached [X]% LLM-judged faithfulness and [Y]% correct refusals.
- Shipped a documented REST API, a pytest suite, CI and a free public demo with abuse limits.

**Questions you will be asked:**

| Question | A strong answer includes |
|---|---|
| Why RAG instead of [fine-tuning](/glossary/fine-tuning)? | Knowledge changes; citations and verifiability; no training cost. Fine-tuning teaches style, not facts |
| How did you choose the chunk size? | Your experiment table, and the precision-vs-context trade-off |
| How do you prevent hallucinations? | You reduce and detect them: grounding prompt, threshold, fallback, citation check, faithfulness eval |
| Retrieval returns bad results. Debug it. | Separate retrieval from generation; inspect chunks; then parsing, chunking, rewriting, hybrid, reranking |
| How would this scale to millions of chunks? | Managed vector DB with HNSW, async ingestion, batched embeddings, caching, per-tenant filters |
| What are the security risks? | Prompt injection through PDFs, personal data in uploads, key leakage, cost-based abuse, and your mitigations |

## Final checklist

- [ ] Parsing looks right on 5 papers; references excluded
- [ ] Chunks respect sections; overlap works
- [ ] Per-paper filter, threshold, and follow-up rewriting work
- [ ] Citations shown, invalid ones flagged, "not found" verified
- [ ] Five summary and comparison claims checked by hand
- [ ] API and UI work end to end, with friendly errors
- [ ] Golden set, baseline, two experiments with conclusions
- [ ] Tests pass locally and in CI; Docker runs from a clean clone
- [ ] No secrets or PDFs in git; limits on the public demo
- [ ] README with demo, diagram, results table and limitations

### What you learned

- Tests fake the slow, random parts and pin the logic.
- A free public demo needs limits and build-time data.
- Presentation, numbers and honest limitations are what make a project convincing.

**Keep building:** [Build LLM Apps with RAG](/courses/llm-apps-with-rag), [Evals for LLM Apps](/courses/evals-for-llm-apps), and [AI Security for Builders](/courses/ai-security-for-builders). Back to the [PaperPilot project page](/projects/paperpilot).
