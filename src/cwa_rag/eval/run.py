"""Run the golden set through every retrieval mode and write a report.

cwa-rag eval                       # bm25 vs dense vs hybrid, writes eval/results.json
cwa-rag eval --modes bm25,dense,hybrid,rerank
cwa-rag eval --check               # CI gate: fail if hybrid drops below THRESHOLDS
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from ..config import get_settings
from ..pipeline import RagPipeline
from ..retriever import Mode, Reranker
from .metrics import best_threshold, hit_at, ndcg_at, percentile, post_ranking, reciprocal_rank

# Regression gate for the default (hybrid) mode. Set a little below the current
# numbers so noise does not fail CI, but a real regression does.
THRESHOLDS = {"hit@1": 0.80, "hit@5": 0.95, "mrr@10": 0.88}


def load_golden(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def evaluate_mode(p: RagPipeline, items: list[dict], mode: Mode, k: int = 10) -> dict:
    per_kind: dict[str, list[dict]] = defaultdict(list)
    rows, latencies, pos_sim, neg_sim, misses = [], [], [], [], []
    for it in items:
        t0 = time.perf_counter()
        hits = p.search(it["query"], k=k, mode=mode)
        latencies.append((time.perf_counter() - t0) * 1000)
        top_sim = max((h.similarity for h in hits), default=0.0)
        if not it["relevant"]:
            neg_sim.append(top_sim)
            continue
        pos_sim.append(top_sim)
        ranked = post_ranking([h.chunk.slug for h in hits])
        rel = set(it["relevant"])
        row = {
            "hit@1": hit_at(ranked, rel, 1),
            "hit@3": hit_at(ranked, rel, 3),
            "hit@5": hit_at(ranked, rel, 5),
            "mrr@10": reciprocal_rank(ranked, rel, 10),
            "ndcg@10": ndcg_at(ranked, rel, 10),
        }
        rows.append(row)
        per_kind[it["kind"]].append(row)
        if not row["hit@5"]:
            misses.append({"id": it["id"], "query": it["query"], "got": ranked[:3]})

    def avg(rs: list[dict]) -> dict:
        return {m: round(statistics.mean(r[m] for r in rs), 3) for m in rs[0]} if rs else {}

    threshold, bal_acc = best_threshold(pos_sim, neg_sim) if neg_sim else (0.0, 0.0)
    return {
        "mode": mode,
        "n": len(rows),
        "overall": avg(rows),
        "by_kind": {kind: {"n": len(rs), **avg(rs)} for kind, rs in sorted(per_kind.items())},
        "latency_ms": {
            "p50": round(percentile(latencies, 50), 1),
            "p95": round(percentile(latencies, 95), 1),
        },
        "refusal": {
            "threshold": round(threshold, 3),
            "balanced_accuracy": round(bal_acc, 3),
            "answerable_min_sim": round(min(pos_sim), 3) if pos_sim else None,
            "unanswerable_max_sim": round(max(neg_sim), 3) if neg_sim else None,
        },
        "misses@5": misses,
    }


def print_table(results: list[dict]) -> None:
    cols = ["hit@1", "hit@3", "hit@5", "mrr@10", "ndcg@10"]
    print(f"\n{'mode':<8}" + "".join(f"{c:>9}" for c in cols) + f"{'p50 ms':>9}")
    for r in results:
        print(
            f"{r['mode']:<8}"
            + "".join(f"{r['overall'][c]:>9.3f}" for c in cols)
            + f"{r['latency_ms']['p50']:>9.1f}"
        )
    hybrid = next((r for r in results if r["mode"] == "hybrid"), results[-1])
    print("\nHybrid by query type (hit@5 / mrr@10):")
    for kind, m in hybrid["by_kind"].items():
        print(f"  {kind:<14} n={m['n']:<3} {m['hit@5']:.3f} / {m['mrr@10']:.3f}")
    print(f"\nRefusal threshold (max similarity): {hybrid['refusal']}")
    for miss in hybrid["misses@5"]:
        print(f"  MISS {miss['id']}: {miss['query']}  ->  {miss['got']}")


def main(golden: str, out: str, modes: list[str], check: bool) -> None:
    p = RagPipeline.from_settings(get_settings())
    items = load_golden(golden)
    results = []
    for m in modes:
        if m == "rerank":  # hybrid shortlist re-scored by a cross-encoder
            p.retriever.reranker = Reranker(get_settings().rerank_model)
            r = evaluate_mode(p, items, "hybrid")
            r["mode"] = "rerank"
            p.retriever.reranker = None
        else:
            r = evaluate_mode(p, items, m)  # type: ignore[arg-type]
        results.append(r)
    print_table(results)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    report = {"embedding_model": p.retriever.index.manifest.get("embedding_model"), "results": results}
    Path(out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    if check:
        hybrid = next(r for r in results if r["mode"] == "hybrid")["overall"]
        failed = {m: (hybrid[m], t) for m, t in THRESHOLDS.items() if hybrid[m] < t}
        if failed:
            print(f"\nEVAL GATE FAILED: {failed}")
            sys.exit(1)
        print("\nEval gate passed.")
