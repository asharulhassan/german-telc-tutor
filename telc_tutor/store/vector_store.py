"""Chroma vector store for curriculum + Anki-weighted retrieval."""
from pathlib import Path
from typing import Any, List, Dict, Optional

import chromadb
from chromadb.config import Settings

# Lazy embedding model load
_embedding_model = None


def _get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        import telc_tutor.config as config
        _embedding_model = SentenceTransformer(config.EMBEDDING_MODEL)
    return _embedding_model


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = _get_embedding_model()
    return model.encode(texts, show_progress_bar=len(texts) > 50).tolist()


class VectorStore:
    """Chroma collection for German curriculum chunks. Metadata: theme_id, cefr, source, weak (0/1)."""

    COLLECTION = "telc_curriculum"

    def __init__(self, persist_directory: Optional[Any] = None):
        import telc_tutor.config as config
        self.persist_directory = str(persist_directory or config.STORE_DIR)
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            self.COLLECTION,
            metadata={"description": "TELC German curriculum chunks"},
        )
        self._embed = _get_embedding_model()

    def add(
        self,
        ids: list[str],
        texts: list[str],
        metadatas: list[dict[str, Any]],
    ) -> None:
        embeddings = self._embed.encode(texts, show_progress_bar=len(texts) > 50).tolist()
        self.collection.add(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)

    def query(
        self,
        query_text: str,
        top_k: int = 5,
        where: Optional[Dict] = None,
        where_document: Optional[Dict] = None,
    ) -> List[Dict]:
        q_emb = self._embed.encode([query_text]).tolist()
        res = self.collection.query(
            query_embeddings=q_emb,
            n_results=top_k,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances"],
        )
        out = []
        for i in range(len(res["ids"][0])):
            out.append({
                "id": res["ids"][0][i],
                "document": res["documents"][0][i],
                "metadata": res["metadatas"][0][i] or {},
                "distance": res["distances"][0][i],
            })
        return out

    def count(self) -> int:
        return self.collection.count()

    def update_metadata(self, ids: list[str], metadatas: list[dict]) -> None:
        self.collection.update(ids=ids, metadatas=metadatas)
