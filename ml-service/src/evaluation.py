"""Binary relevance ranking metrics for one customer.

Missing result positions count as misses; duplicate predictions earn no extra credit.
Empty relevance sets yield zero (report their count separately in aggregate evaluation).
"""
from math import log2


def _hits(actual, predicted, k):
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer")
    relevant = set(actual)
    seen = set()
    hits = []
    for item in list(predicted)[:k]:
        hits.append(int(item in relevant and item not in seen))
        seen.add(item)
    return relevant, hits


def precision_at_k(actual, predicted, k=3):
    _, hits = _hits(actual, predicted, k)
    return sum(hits) / k


def recall_at_k(actual, predicted, k=3):
    relevant, hits = _hits(actual, predicted, k)
    return sum(hits) / len(relevant) if relevant else 0.0


def hit_rate_at_k(actual, predicted, k=3):
    _, hits = _hits(actual, predicted, k)
    return float(any(hits))


def ndcg_at_k(actual, predicted, k=3):
    relevant, hits = _hits(actual, predicted, k)
    dcg = sum(hit / log2(i + 2) for i, hit in enumerate(hits))
    ideal = sum(1 / log2(i + 2) for i in range(min(k, len(relevant))))
    return dcg / ideal if ideal else 0.0


def map_at_k(actual, predicted, k=3):
    """Average precision for one customer; average across customers for MAP."""
    relevant, hits = _hits(actual, predicted, k)
    if not relevant:
        return 0.0
    return sum(sum(hits[:i + 1]) / (i + 1) for i, hit in enumerate(hits) if hit) / min(k, len(relevant))
