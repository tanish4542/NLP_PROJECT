"""Reproducible relevance metrics for ChatRank."""

from typing import Iterable, List, Sequence, Set


def precision_at_k(relevant: Set[str], retrieved: Sequence[str], k: int) -> float:
    if k <= 0:
        return 0.0
    retrieved_at_k = retrieved[:k]
    if not retrieved_at_k:
        return 0.0
    return sum(document in relevant for document in retrieved_at_k) / len(retrieved_at_k)


def recall_at_k(relevant: Set[str], retrieved: Sequence[str], k: int) -> float:
    if not relevant:
        return 0.0
    retrieved_at_k = set(retrieved[:k])
    return len(relevant & retrieved_at_k) / len(relevant)


def f1_at_k(relevant: Set[str], retrieved: Sequence[str], k: int) -> float:
    precision = precision_at_k(relevant, retrieved, k)
    recall = recall_at_k(relevant, retrieved, k)
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def average_precision(relevant: Set[str], retrieved: Sequence[str]) -> float:
    if not relevant:
        return 0.0
    hits = 0
    precision_sum = 0.0
    for position, document in enumerate(retrieved, start=1):
        if document in relevant:
            hits += 1
            precision_sum += hits / position
    return precision_sum / len(relevant)


def reciprocal_rank(relevant: Set[str], retrieved: Sequence[str]) -> float:
    for position, document in enumerate(retrieved, start=1):
        if document in relevant:
            return 1.0 / position
    return 0.0


def mean_average_precision(
    relevance_by_query: Iterable[Set[str]],
    retrieval_by_query: Iterable[Sequence[str]],
) -> float:
    query_relevance = list(relevance_by_query)
    query_retrieval = list(retrieval_by_query)
    if not query_relevance:
        return 0.0
    return sum(
        average_precision(relevant, retrieved)
        for relevant, retrieved in zip(query_relevance, query_retrieval)
    ) / len(query_relevance)


def mean_reciprocal_rank(
    relevance_by_query: Iterable[Set[str]],
    retrieval_by_query: Iterable[Sequence[str]],
) -> float:
    query_relevance = list(relevance_by_query)
    query_retrieval = list(retrieval_by_query)
    if not query_relevance:
        return 0.0
    return sum(
        reciprocal_rank(relevant, retrieved)
        for relevant, retrieved in zip(query_relevance, query_retrieval)
    ) / len(query_relevance)
