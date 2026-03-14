from restaurant.vectorstore import MenuKnowledgeBase


class SemanticRetriever:
    def __init__(self, knowledge_base: MenuKnowledgeBase):
        self.knowledge_base = knowledge_base

    def retrieve(self, dishes):
        return self.knowledge_base.ingest_and_retrieve(dishes)
