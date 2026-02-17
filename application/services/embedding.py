from chromadb.api.types import EmbeddingFunction
from typing import Sequence
from sentence_transformers import SentenceTransformer


class MyEmbeddingFunction(EmbeddingFunction):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def __call__(self, input: Sequence[str]) -> list[list[float]]:
        return self.model.encode(list(input)).tolist()
