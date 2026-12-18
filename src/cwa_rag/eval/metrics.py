"""Retrieval metrics at the post level (a hit is any chunk of a relevant post)."""

from __future__ import annotations

import math


def post_ranking(slugs: list[str]) -> list[str]:
    """Collapse a chunk ranking into a post ranking, keeping first appearance."""
    seen: list[str] = []
    for s in slugs:
        if s not in seen:
            seen.append(s)
    return seen


def hit_at(ranked: list[str], relevant: set[str], k: int) -> float:
    return float(any(s in relevant for s in ranked[:k]))


def reciprocal_rank(ranked: list[str], relevant: set[str], k: int = 10) -> float:
    for i, s in enumerate(ranked[:k], start=1):
        if s in relevant:
            return 1.0 / i
    return 0.0


def ndcg_at(ranked: list[str], relevant: set[str], k: int = 10) -> float:
    dcg = sum(1.0 / math.log2(i + 1) for i, s in enumerate(ranked[:k], start=1) if s in relevant)
    ideal = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(relevant), k) + 1))
    return dcg / ideal if ideal else 0.0


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    v = sorted(values)
    i = min(len(v) - 1, max(0, round(p / 100 * (len(v) - 1))))
    return v[i]


def best_threshold(pos: list[float], neg: list[float]) -> tuple[float, float]:
    """Threshold on max similarity that best separates answerable from unanswerable
    questions (balanced accuracy). Returns (threshold, balanced_accuracy)."""
    best = (0.0, 0.0)
    for t in sorted(set(pos + neg)):
        tpr = sum(x >= t for x in pos) / len(pos)
        tnr = sum(x < t for x in neg) / len(neg)
        acc = (tpr + tnr) / 2
        if acc > best[1]:
            best = (t, acc)
    return best
