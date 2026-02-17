from chromadb import Client
from chromadb.config import Settings
from application.services.embedding import MyEmbeddingFunction


class VectorStoreManager:
    def __init__(self):
        self.client = Client()
        self.embedding_function = MyEmbeddingFunction()

    def get_collection(self, user_id: int):
        collection_name = f"user_{user_id}"
        return self.client.get_or_create_collection(name=collection_name, embedding_function=self.embedding_function)

    def build_rag_context(self, user_id: int, query: str, top_k: int = 5, include_metadata: bool = False) -> str:
        collection = self.get_collection(user_id=user_id)

        if collection.count() == 0:
            return ""

        results = collection.query(query_texts=[query], n_results=top_k)

        chunks = []
        for i in range(len(results["documents"][0])):
            content = results["documents"][0][i]
            if include_metadata:
                meta = results["metadatas"][0][i]
                content = f"Page {meta.get('page', '?')} - {meta.get('filename', '')}:\n{content}"
            chunks.append(content)

        return "\n\n".join(chunks)


vector_store = VectorStoreManager()
