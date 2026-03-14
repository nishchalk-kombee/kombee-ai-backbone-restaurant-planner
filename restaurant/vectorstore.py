from __future__ import annotations

import hashlib
import math
import shutil
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from restaurant.constants import RECIPES
from restaurant.schemas import MenuDish


class DeterministicHashEmbeddings(Embeddings):
    def __init__(self, dimension: int = 64):
        self.dimension = dimension

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def _embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimension
        tokens = text.lower().split() or [text.lower()]
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest() * 2
            for index in range(self.dimension):
                vector[index] += (digest[index] / 255.0) - 0.5
        norm = math.sqrt(sum(component * component for component in vector)) or 1.0
        return [component / norm for component in vector]


class MenuKnowledgeBase:
    def __init__(self, store_path: Path):
        self.store_path = store_path
        self.embeddings = DeterministicHashEmbeddings()

    def ingest_and_retrieve(self, dishes: list[MenuDish]) -> list[str]:
        documents = [self._dish_document(dish) for dish in dishes]
        if not documents:
            return []

        try:
            from langchain_community.vectorstores import FAISS

            if self.store_path.exists():
                shutil.rmtree(self.store_path)
            self.store_path.mkdir(parents=True, exist_ok=True)

            vector_store = FAISS.from_documents(documents, self.embeddings)
            vector_store.save_local(str(self.store_path))
            query = " ".join(dish.dish_name for dish in dishes)
            retrieved = vector_store.similarity_search(query, k=min(4, len(documents)))
            return [document.page_content for document in retrieved]
        except Exception:
            return [document.page_content for document in documents[:4]]

    def _dish_document(self, dish: MenuDish) -> Document:
        ingredients = ", ".join(
            f"{item['ingredient']} ({item['qty_per_serving']}{item['unit']} per serving)"
            for item in RECIPES[dish.dish_name]
        )
        return Document(
            page_content=(
                f"Dish: {dish.dish_name}\n"
                f"Servings: {dish.servings}\n"
                f"Ingredients: {ingredients}"
            ),
            metadata={"dish_name": dish.dish_name, "servings": dish.servings},
        )
