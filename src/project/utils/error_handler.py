import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


async def retry_async(factory: Callable[[], Awaitable[T]], retries: int = 2) -> T:
    last_error = None
    for _ in range(retries + 1):
        try:
            return await factory()
        except Exception as exc:  # pragma: no cover - generic helper
            last_error = exc
    raise last_error  # type: ignore[misc]
