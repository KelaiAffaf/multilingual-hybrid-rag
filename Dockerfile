FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    FASTEMBED_CACHE_PATH=/app/.models HF_HUB_DISABLE_PROGRESS_BARS=1
WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# Build the index into the image: the container starts ready, with no download at runtime.
COPY data/corpus ./data/corpus
RUN cwa-rag ingest

RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "cwa_rag.api:app", "--host", "0.0.0.0", "--port", "8000"]
