"""Settings, read from environment variables (prefix CWA_) or a .env file."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CWA_", env_file=".env", extra="ignore")

    corpus_dir: Path = Path("data/corpus/blog")
    index_dir: Path = Path("data/index")
    site_url: str = "https://www.codewithafaf.com"

    # Chunking (word counts: cheap, language-neutral, close enough to tokens for budgeting)
    chunk_words: int = 220
    chunk_overlap: int = 40

    # Retrieval
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    candidates: int = 30  # per retriever, before fusion
    rrf_k: int = 60
    top_k: int = 6
    max_chunks_per_post: int = 2  # diversity: one long post cannot fill every slot
    rerank: bool = False
    query_expansion: bool = True  # glossary-based EN<->FR expansion of the BM25 query
    glossary_path: Path = Path("data/corpus/glossary.json")
    rerank_model: str = "BAAI/bge-reranker-v2-m3-int8"

    # Answering
    llm_provider: str = "extractive"  # extractive | anthropic | gemini | openai
    llm_model: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""  # for OpenAI-compatible servers
    llm_timeout_s: float = 30.0
    # Below this cosine (best hit), refuse instead of answering. 0.45 is calibrated on the
    # golden set by `cwa-rag eval` (see the refusal block in eval/results.json).
    min_relevance: float = 0.45


@lru_cache
def get_settings() -> Settings:
    return Settings()
