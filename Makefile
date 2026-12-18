.PHONY: install sync ingest test lint eval serve docker

install:
	pip install -e ".[dev]"

sync:            ## copy posts from a local clone of the codewithAfaf site
	python scripts/sync_corpus.py ../codewithAfaf/content/blog

ingest:
	cwa-rag ingest

test:
	pytest --cov=cwa_rag --cov-report=term-missing

lint:
	ruff check . && ruff format --check . && mypy src

eval:
	cwa-rag eval --check

serve:
	uvicorn cwa_rag.api:app --reload

docker:
	docker build -t cwa-rag . && docker run --rm -p 8000:8000 --env-file .env cwa-rag
