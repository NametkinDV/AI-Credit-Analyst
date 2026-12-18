from rank_bm25 import BM25Plus
import pymorphy3
from repository import getDataFromTXT
import re

morph = pymorphy3.MorphAnalyzer()

def tokenize(text: str) -> list[str]:
    words = re.findall(r"[а-яёa-z0-9]+", text.lower())
    return [morph.parse(word)[0].normal_form for word in words]


def split_into_chunks(text: str, max_length: int = 1000) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]

    chunks = []
    current = ""

    for paragraph in paragraphs:
        if len(current) + len(paragraph) <= max_length:
            current += paragraph + "\n"
        else:
            if current:
                chunks.append(current.strip())

            while len(paragraph) > max_length:
                chunks.append(paragraph[:max_length])
                paragraph = paragraph[max_length:]

            current = paragraph + "\n"

    if current:
        chunks.append(current.strip())

    return chunks


class TextRetriever:
    def __init__(self, companies: list[str]):
        self.documents = {}
        self.indexes = {}

        for name_comp in companies:
            text = getDataFromTXT(f"test_data/data/{name_comp}/description.txt")
            chunks = split_into_chunks(text)

            self.documents[name_comp] = [
                {
                    "text": chunk,
                    "chunk": index
                }
                for index, chunk in enumerate(chunks)
            ]

            tokenized = [ tokenize(document["text"]) for document in self.documents[name_comp]]
            self.indexes[name_comp] = BM25Plus(tokenized)

    def search(self, query: str, company: str, top_k: int = 3) -> list[dict]:
        documents = self.documents.get(company)
        index = self.indexes.get(company)

        if not documents or index is None:
            return []

        query_tokens = tokenize(query)
        scores = index.get_scores(query_tokens)

        ranked = sorted(enumerate(scores), key=lambda item: item[1], reverse=True)
        results = []

        for document_index, score in ranked:
            document = documents[document_index]

            # Проверяем, есть ли хотя бы одно совпадение слов
            document_tokens = set(tokenize(document["text"]))

            if not set(query_tokens).intersection(document_tokens):
                continue

            result = document.copy()
            result["score"] = float(score)
            results.append(result)

            if len(results) >= top_k:
                break

        return results