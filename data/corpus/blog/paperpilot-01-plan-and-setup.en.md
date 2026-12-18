---
title: "Build PaperPilot 01: Plan the Project and Set Up Your Environment"
summary: What we are building, the two pipelines behind it, the design decisions you will defend in an interview, and a clean Python setup with one config file.
date: 2026-11-02
time: 09:00
series: Build PaperPilot
part: 1
tags: RAG, Python, Project, Setup
cover: /projects/paperpilot/architecture.jpg
---

> **Build PaperPilot** is a 9-step tutorial. You build a real AI research assistant that answers questions about papers **with citations**, summarizes them and compares them. Try the [live demo](/projects/paperpilot) first, and keep the [full code](https://github.com/KelaiAffaf/codewithAfaf/tree/main/projects/paperpilot) open in another tab.

## What we are building

PaperPilot reads research-paper PDFs and lets you:

- **Ask** a question and get a short answer where every claim cites a passage, like [2], with the paper, section and page.
- **Summarize** a paper: a TL;DR plus Problem, Method, Data, Results and Limitations, each with its sources.
- **Compare** 2 to 5 papers in a table, with citations inside the cells.

A general chatbot with a pasted PDF gives answers without page numbers, sometimes invented, and struggles with several papers at once. PaperPilot answers **only from the papers you selected**, checks its own citations in code, and says "I couldn't find that" instead of guessing.

## The idea: RAG in 60 seconds

A [large language model](/glossary/llm) knows nothing about *your* PDFs, and 50 papers will never fit in its [context window](/glossary/context-window). [Retrieval-Augmented Generation (RAG)](/glossary/rag) solves both problems in two stages:

1. **Index once.** Split each paper into small passages ([chunks](/glossary/chunking)), turn each chunk into an [embedding](/glossary/embedding) (a list of numbers that captures its meaning), and store the vectors in a [vector database](/glossary/vector-database).
2. **Answer many times.** Turn the question into a vector, find the closest chunks, and give *only those* to the model with the instruction to answer from them and cite them.

![PaperPilot's two pipelines: ingestion once per paper, then question answering on every question](/projects/paperpilot/architecture.svg)

## Design decisions (be ready to defend them)

| Decision | Our choice | Why |
|---|---|---|
| Framework | Plain Python, no LangChain | You understand and can explain every step |
| Chunks | ~220 words, 40-word overlap, never across sections | One full idea per chunk; overlap keeps boundary facts whole |
| Embeddings | `BAAI/bge-small-en-v1.5` through fastembed | Free, runs on CPU, no data leaves your machine, no PyTorch |
| Vector store | A NumPy matrix saved to disk | Enough for dozens of papers, zero setup, fits a free 512 MB server |
| LLM | Gemini free tier by default | Swappable in one file: Claude, OpenAI, Groq or a local model via Ollama |
| Citations | Numbered passages + a regex check | Cheap, transparent, and you can test it |

> The original build guide uses ChromaDB and sentence-transformers. We keep the same model and the same interface, but use fastembed and NumPy so the live demo fits on a free server. Swapping back touches one file each.

## Set up the project (about 20 minutes)

You need Python 3.11+, git, a code editor, and a free Gemini key from Google AI Studio.

```bash
mkdir paperpilot && cd paperpilot
git init
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
mkdir -p paperpilot tests eval data
touch paperpilot/__init__.py
```

`requirements.txt`:

```text
pymupdf>=1.24
fastembed>=0.4
numpy>=1.26
fastapi>=0.110
uvicorn>=0.29
python-multipart>=0.0.9
httpx>=0.27
python-dotenv>=1.0
rank-bm25>=0.2.2
```

```bash
pip install -r requirements.txt pytest streamlit
```

Create `.env` (never commit it) and add it to `.gitignore` together with `.venv/`, `data/` and `__pycache__/`:

```text
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.1-flash-lite
GEMINI_API_KEY=your-key-here
```

> **Never commit your API key.** Commit a `.env.example` with placeholders instead. If a key ever reaches GitHub, revoke it right away: deleting the commit is not enough.

## One config file

Every other module reads its settings from here, so nothing is hard-coded twice.

```python
# paperpilot/config.py
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    llm_provider: str = os.getenv("LLM_PROVIDER", "gemini")
    llm_model: str = os.getenv("LLM_MODEL", "gemini-3.1-flash-lite")
    embedder: str = os.getenv("EMBEDDER", "fastembed")
    embed_model: str = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    data_dir: str = os.getenv("DATA_DIR", "data")
    top_k: int = int(os.getenv("TOP_K", "6"))
    chunk_words: int = int(os.getenv("CHUNK_WORDS", "220"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "40"))
    min_score: float = float(os.getenv("MIN_SCORE", "0.30"))

    @property
    def upload_dir(self) -> str:
        return os.path.join(self.data_dir, "papers")

    @property
    def index_dir(self) -> str:
        return os.path.join(self.data_dir, "index")


settings = Settings()
```

The real file also has demo settings (upload limits, allowed origins). See [config.py](https://github.com/KelaiAffaf/codewithAfaf/blob/main/projects/paperpilot/paperpilot/config.py).

## Where everything will live

```text
paperpilot/
  config.py     settings
  ingest.py     PDF → paragraphs → chunks         (steps 2-3)
  embed.py      text → vectors                    (step 4)
  store.py      vectors + metadata, search        (step 4)
  prompts.py    prompts, context, citations       (step 5)
  llm.py        the ONLY file that calls a model  (step 5)
  service.py    PaperPilot: ask / summarize / compare (steps 5-6)
  hybrid.py     BM25 + vectors (step 8, stretch)
api.py          REST API                          (step 7)
streamlit_app.py web UI                           (step 7)
eval/           golden set + metrics              (step 8)
tests/          pytest                            (steps 2-9)
```

Parsing, storage, prompting and the LLM client are separate. Changing the model touches one file; changing the vector database touches one file. That separation is what reviewers look for.

> **Checkpoint 1.** `python -c "from paperpilot.config import settings; print(settings)"` prints your settings without errors.

### What you learned

- RAG = index once (chunk, embed, store), then answer many times (retrieve, generate with citations).
- Every design choice has a reason and an alternative you can name.
- One config file and separate modules keep the project easy to change.

**Go deeper:** the [Build LLM Apps with RAG](/courses/llm-apps-with-rag) course covers RAG from first principles, with mentoring.

## Next step

**Step 2: [parse PDFs into clean text](/blog/paperpilot-02-parse-pdfs).** Garbage in, garbage out: we turn messy two-column PDFs into clean paragraphs tagged with section and page.
