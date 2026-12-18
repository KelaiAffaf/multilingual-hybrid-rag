import pytest

from cwa_rag.eval.metrics import best_threshold, hit_at, ndcg_at, percentile, post_ranking, reciprocal_rank


def test_post_ranking_keeps_first_appearance():
    assert post_ranking(["a", "b", "a", "c", "b"]) == ["a", "b", "c"]


def test_rank_metrics():
    ranked, rel = ["x", "a", "y"], {"a"}
    assert hit_at(ranked, rel, 1) == 0.0 and hit_at(ranked, rel, 2) == 1.0
    assert reciprocal_rank(ranked, rel) == 0.5
    assert ndcg_at(["a"], {"a"}) == 1.0
    assert ndcg_at(ranked, {"a", "y"}) == pytest.approx((1 / 1.585 + 1 / 2) / (1 + 1 / 1.585), rel=1e-3)
    assert reciprocal_rank(["x"], {"a"}) == 0.0


def test_percentile_and_threshold():
    assert percentile([5, 1, 3], 50) == 3
    t, acc = best_threshold(pos=[0.6, 0.7, 0.8], neg=[0.2, 0.3])
    assert 0.3 < t <= 0.6 and acc == 1.0
