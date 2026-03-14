from abc import ABC, abstractmethod
from typing import Any


class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(self, *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError
