from project.vectordatabase.base_db import BaseVectorDatabase


class ChromaVectorDatabase(BaseVectorDatabase):
    def ingest_and_retrieve(self, *args, **kwargs):
        raise NotImplementedError("ChromaDB scaffolding created; runtime integration not yet wired.")
