---
title: "Build PaperPilot 07: REST API, Web UI, and Everything That Can Go Wrong"
summary: A thin FastAPI layer with docs at /docs, a Streamlit UI with sources under every answer, and the boring parts that separate a demo from software: limits, friendly errors, retries, secrets.
date: 2026-11-02
time: 10:00
series: Build PaperPilot
part: 7
tags: FastAPI, Streamlit, Python, Production
cover: /projects/paperpilot/architecture.jpg
---

> Step 7 of **Build PaperPilot**. Previous: [summaries and comparison](/blog/paperpilot-06-summaries-and-comparison).

## Make it robust first

| Risk | What we do |
|---|---|
| Scanned or empty PDFs | `add_pdf` raises "No extractable text found. Is this a scanned PDF?"; the UI and API show it as a friendly message |
| Huge uploads | Size limit (25 MB), clear 413 error |
| LLM errors, rate limits | Retry with exponential backoff in `llm.py`; the API returns a readable 503, never a stack trace |
| Duplicate uploads | Content hash as paper ID, already done in step 2 |
| Invented citations | `invalid_citations` returned with every answer; the UI shows a warning |
| Prompt injection in PDFs | Passages are data, not instructions: rule 6 of the system prompt, and instructions stay in the system role |
| Secrets | Keys only in environment variables; never log full prompts that contain user documents |
| Public demo abuse | Uploads off, per-IP and daily request limits (below) |

## The REST API

All logic lives in `PaperPilot`, so the API is thin. FastAPI generates interactive docs at `/docs`.

```python
# api.py (extract)
app = FastAPI(title="PaperPilot API", version="1.0")
pp = PaperPilot()


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    paper_ids: list[str] | None = None
    history: list[tuple[str, str]] = Field(default_factory=list, max_length=12)


@app.post("/ask")
def ask(body: AskIn, request: Request):
    spend(request, 2 if body.history else 1)     # demo limits; follow-ups cost one extra call
    return llm_call(pp.ask, body.question, body.paper_ids, body.history)


@app.get("/papers/{paper_id}/summary")
def summary(paper_id: str, request: Request):
    if not pp.store.has_paper(paper_id):
        raise HTTPException(404, "Unknown paper.")
    if paper_id not in pp._summaries:            # cached summaries are free
        spend(request, 1)
    return llm_call(pp.summarize, paper_id)
```

`llm_call` turns an `LLMError` into a 503 with a human message. `spend` enforces the demo limits only when `DEMO_MODE=true`: 15 requests per hour per IP and 300 per day in total, so a free API key can't be drained. Full file: [api.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/api.py).

```bash
uvicorn api:app --reload
# open http://127.0.0.1:8000/docs
curl -F "file=@data/papers/attention.pdf" http://127.0.0.1:8000/papers
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
     -d '{"question": "What optimizer and learning-rate schedule were used?"}'
```

> **Checkpoint 7a.** Open `/docs`, upload a PDF, list papers, ask a question and compare two papers, all from the browser. Put a screenshot of that page in your README.

## The web UI

Streamlit reruns your script top to bottom on every interaction, so keep the expensive object behind `@st.cache_resource` and the conversation in `st.session_state`.

```python
# streamlit_app.py (extract)
@st.cache_resource
def get_app() -> PaperPilot:
    return PaperPilot()


def show_sources(hits, invalid=()):
    if invalid:
        st.warning(f"The model cited passage(s) {list(invalid)} that were not retrieved. Verify manually.")
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        with st.expander(f"[{i}] {m['title'][:48]} | {m['section']} | p.{m['page']} | score {h['score']:.2f}"):
            st.write(h["text"])
```

The sidebar holds the library (upload + which papers to search), with three tabs: **Ask**, **Summarize**, **Compare**. Full file: [streamlit_app.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/streamlit_app.py). The [live demo](/projects/paperpilot) on this site uses the same API with a React front end.

```bash
streamlit run streamlit_app.py
```

> **Checkpoint 7b.** Upload two PDFs, ask a question, ask a follow-up with "it" or "that method", generate a summary, run a comparison. Then try to break it: a scanned PDF, an off-topic question, no paper selected. Fix whatever crashes. Record a 60 to 90 second screen capture: it becomes your demo.

### What you learned

- A thin API over one service class keeps UI and API consistent.
- Friendly failures, limits and retries are part of the product.
- A public demo needs protection for your API budget.

**Go deeper:** reading logs and stack traces when the UI fails: [Les logs parlent](/blog/learn-to-read-logs). Shipping and running services: [MLOps: Ship Models to Production](/courses/mlops-ship-models-to-production).

## Next step

**Step 8: [evaluation](/blog/paperpilot-08-evaluation).** We replace "it seems to work" with numbers.
