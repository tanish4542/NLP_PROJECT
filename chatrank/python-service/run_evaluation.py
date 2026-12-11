"""Run the reproducible local ChatRank sample relevance evaluation."""

import json
from pathlib import Path

from evaluation import (
    mean_average_precision,
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
    f1_at_k,
)


def main() -> None:
    path = Path(__file__).with_name("sample_evaluation.json")
    dataset = json.loads(path.read_text())
    relevance_by_query = []
    retrieval_by_query = []

    print(dataset["description"])
    for item in dataset["queries"]:
        relevant = set(item["relevant"])
        retrieved = item["ranked"]
        relevance_by_query.append(relevant)
        retrieval_by_query.append(retrieved)
        print(
            item["query"],
            {
                "P@3": round(precision_at_k(relevant, retrieved, 3), 4),
                "R@3": round(recall_at_k(relevant, retrieved, 3), 4),
                "F1@3": round(f1_at_k(relevant, retrieved, 3), 4),
            },
        )

    print("MAP:", round(mean_average_precision(relevance_by_query, retrieval_by_query), 4))
    print("MRR:", round(mean_reciprocal_rank(relevance_by_query, retrieval_by_query), 4))


if __name__ == "__main__":
    main()
