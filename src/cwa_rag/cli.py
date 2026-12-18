"""Command line: cwa-rag ingest | search | ask | eval"""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import asdict

from .config import get_settings
from .embeddings import make_embedder
from .index import SearchIndex, build_index
from .loader import load_corpus
from .pipeline import RagPipeline
from .retriever import Filters


def cmd_ingest(args: argparse.Namespace) -> None:
    s = get_settings()
    docs = list(load_corpus(s.corpus_dir, s.site_url))
    embedder = make_embedder(s.embedding_model)
    previous = None
    if not args.full and (s.index_dir / "manifest.json").exists():
        previous = SearchIndex.load(s.index_dir)
    index, stats = build_index(docs, embedder, s.chunk_words, s.chunk_overlap, previous)
    index.save(s.index_dir)
    print(json.dumps(asdict(stats), indent=2))


def _filters(args: argparse.Namespace) -> Filters:
    return Filters(lang=args.lang, series=args.series, tags=args.tag or [])


def cmd_search(args: argparse.Namespace) -> None:
    p = RagPipeline.from_settings(get_settings())
    for i, h in enumerate(p.search(args.query, args.k, _filters(args), args.mode), start=1):
        print(f"{i}. [{h.chunk.lang}] {h.chunk.title}")
        print(f"   {h.chunk.section or '(intro)'}  sim={h.similarity:.3f}  ranks={h.ranks}")
        print(f"   {h.chunk.url}")


def cmd_ask(args: argparse.Namespace) -> None:
    p = RagPipeline.from_settings(get_settings())
    a = p.ask(args.question, _filters(args))
    print(a.text, "\n")
    for c in a.citations:
        print(f"[{c.n}] {c.title} / {c.section}\n    {c.url}")
    print(f"\ngrounded={a.grounded} timings_ms={a.timings_ms}")


def cmd_eval(args: argparse.Namespace) -> None:
    from .eval.run import main as eval_main

    eval_main(args.golden, args.out, args.modes.split(","), args.check)


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s %(message)s")
    ap = argparse.ArgumentParser(prog="cwa-rag", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("ingest", help="build or update the index")
    i.add_argument("--full", action="store_true", help="re-embed everything")
    i.set_defaults(fn=cmd_ingest)

    for name, fn in (("search", cmd_search), ("ask", cmd_ask)):
        c = sub.add_parser(name)
        c.add_argument("query" if name == "search" else "question")
        c.add_argument("--lang", choices=["en", "fr"])
        c.add_argument("--series")
        c.add_argument("--tag", action="append")
        if name == "search":
            c.add_argument("-k", type=int, default=6)
            c.add_argument("--mode", choices=["hybrid", "dense", "bm25"], default="hybrid")
        c.set_defaults(fn=fn)

    e = sub.add_parser("eval", help="retrieval metrics on the golden set")
    e.add_argument("--golden", default="eval/golden.jsonl")
    e.add_argument("--out", default="eval/results.json")
    e.add_argument("--modes", default="bm25,dense,hybrid")
    e.add_argument("--check", action="store_true", help="exit 1 if hybrid misses the thresholds")
    e.set_defaults(fn=cmd_eval)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
