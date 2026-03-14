from project.vectordatabase.base_db import BaseVectorDatabase


class WeaviateVectorDatabase(BaseVectorDatabase):
    def ingest_and_retrieve(self, *args, **kwargs):
        raise NotImplementedError("Weaviate scaffolding created; runtime integration not yet wired.")
