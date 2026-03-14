from abc import ABC, abstractmethod


class BaseVectorDatabase(ABC):
    @abstractmethod
    def ingest_and_retrieve(self, *args, **kwargs):
        raise NotImplementedError
