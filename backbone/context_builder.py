from __future__ import annotations

from pathlib import Path

from backbone.config import Settings
from backbone.schemas import RetrievedContext


class ContextBuilder:
    """Optional RAG context retrieval for future Restaurant Planner integration."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def build(self, prompt: str) -> RetrievedContext:
        if not self.settings.enable_rag:
            return RetrievedContext(enabled=False, snippets=[], source="disabled")

        store_path = Path(self.settings.vector_store_path)
        if not store_path.exists():
            return RetrievedContext(
                enabled=True,
                snippets=[],
                source=self.settings.vector_provider,
                note="Vector store not found yet. Restaurant Planner ingestion will populate it.",
            )

        try:
            if self.settings.vector_provider.lower() == "faiss":
                from langchain_community.embeddings import FakeEmbeddings
                from langchain_community.vectorstores import FAISS

                vector_store = FAISS.load_local(
                    str(store_path),
                    embeddings=FakeEmbeddings(size=256),
                    allow_dangerous_deserialization=True,
                )
                docs = vector_store.similarity_search(prompt, k=3)
            elif self.settings.vector_provider.lower() == "chroma":
                from langchain_community.embeddings import FakeEmbeddings
                from langchain_community.vectorstores import Chroma

                vector_store = Chroma(
                    persist_directory=str(store_path),
                    embedding_function=FakeEmbeddings(size=256),
                )
                docs = vector_store.similarity_search(prompt, k=3)
            else:
                docs = []

            return RetrievedContext(
                enabled=True,
                snippets=[doc.page_content for doc in docs],
                source=self.settings.vector_provider,
            )
        except Exception as exc:  # pragma: no cover
            return RetrievedContext(
                enabled=True,
                snippets=[],
                source=self.settings.vector_provider,
                note=f"Context retrieval unavailable: {exc}",
            )
