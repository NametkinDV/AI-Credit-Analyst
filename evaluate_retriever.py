from retriever import TextRetriever
from test_dataset import test_dataset
from metrics import precision_at_k, recall_at_k, reciprocal_rank


def evaluate_retriever(retriever, dataset, k=2):
    if not dataset:
        raise ValueError("Тестовый набор пуст")

    precisions = []
    recalls = []
    reciprocal_ranks = []

    for item in dataset:
        results = retriever.search(
            query=item["query"],
            company=item["company"],
            top_k=k
        )

        retrieved = [
            result["chunk"] for result in results
        ]

        relevant = item["relevant"]

        precision = precision_at_k(
            retrieved, relevant, k
        )

        recall = recall_at_k(
            retrieved, relevant, k
        )

        rr = reciprocal_rank(
            retrieved, relevant
        )

        precisions.append(precision)
        recalls.append(recall)
        reciprocal_ranks.append(rr)

        print(f"\nЗапрос: {item['query']}")
        print(f"Компания: {item['company']}")
        print(f"Ожидаемые чанки: {relevant}")
        print(f"Найденные чанки: {retrieved}")
        print(f"Precision@{k}: {precision:.3f}")
        print(f"Recall@{k}: {recall:.3f}")
        print(f"RR: {rr:.3f}")

    return {
        f"Precision@{k}": sum(precisions) / len(precisions),
        f"Recall@{k}": sum(recalls) / len(recalls),
        "MRR": sum(reciprocal_ranks) / len(reciprocal_ranks)
    }


if __name__ == "__main__":
    retriever = TextRetriever(["Company_1", "Company_2"])

    metrics = evaluate_retriever(
        retriever,
        test_dataset,
        k=2
    )

    print("\nИТОГОВЫЕ РЕЗУЛЬТАТЫ")

    for name, value in metrics.items():
        print(f"{name}: {value:.3f}")