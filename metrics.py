def precision_at_k(retrieved, relevant, k):
    retrieved_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in retrieved_k if doc in relevant
    )

    return relevant_count / k


def recall_at_k(retrieved, relevant, k):
    if not relevant:
        return 0.0

    retrieved_k = retrieved[:k]

    relevant_count = sum(
        1 for doc in retrieved_k if doc in relevant
    )

    return relevant_count / len(relevant)


def reciprocal_rank(retrieved, relevant):
    for rank, doc in enumerate(retrieved, start=1):
        if doc in relevant:
            return 1 / rank

    return 0.0