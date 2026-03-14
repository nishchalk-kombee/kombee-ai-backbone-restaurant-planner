import tempfile
import unittest
from pathlib import Path

from restaurant.ingestion import MenuIngestionService
from restaurant.vectorstore import MenuKnowledgeBase


class PipelineSmokeTests(unittest.TestCase):
    def test_menu_knowledge_base_returns_documents(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            kb = MenuKnowledgeBase(Path(temp_dir) / "store")
            dishes = MenuIngestionService().parse_dishes("Paneer Butter Masala x 18")
            snippets = kb.ingest_and_retrieve(dishes)
            self.assertTrue(snippets)
