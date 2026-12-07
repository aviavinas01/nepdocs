import re
from typing import Any

from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)


class BM25Retriever:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self.documents = documents
        tokenized = [
            tokenize(document.get("text_normalized") or document.get("text_original") or "")
            for document in documents
        ]
        self.model = BM25Okapi(tokenized)

    def search(self, query: str, limit: int = 10) -> list[tuple[int, float]]:
        scores = self.model.get_scores(tokenize(query))
        ranked = sorted(
            enumerate(scores),
            key=lambda item: item[1],
            reverse=True,
        )
        return [(index, float(score)) for index, score in ranked[:limit]]