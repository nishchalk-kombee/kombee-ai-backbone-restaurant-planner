import tempfile
import unittest
from pathlib import Path

from project.retrievers.semantic_retriever import SemanticRetriever
from restaurant.ingestion import MenuIngestionService
from restaurant.vectorstore import MenuKnowledgeBase


class RetrieverSmokeTests(unittest.TestCase):
    def test_semantic_retriever_returns_snippets(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            kb = MenuKnowledgeBase(Path(temp_dir) / "store")
            retriever = SemanticRetriever(kb)
            dishes = MenuIngestionService().parse_dishes("Paneer Butter Masala x 18")
            snippets = retriever.retrieve(dishes)
            self.assertTrue(snippets)
