from chromadb.api.types import EmbeddingFunction
from typing import Sequence
from sentence_transformers import SentenceTransformer


class MyEmbeddingFunction(EmbeddingFunction):
    def __init__(self, model):
        self.model = model

    def __call__(self, input: Sequence[str]) -> list[list[float]]:
        return self.model.encode(list(input)).tolist()
