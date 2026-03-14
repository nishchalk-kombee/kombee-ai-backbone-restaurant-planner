from project.vectordatabase.base_db import BaseVectorDatabase


class PineconeVectorDatabase(BaseVectorDatabase):
    def ingest_and_retrieve(self, *args, **kwargs):
        raise NotImplementedError("Pinecone scaffolding created; runtime integration not yet wired.")
