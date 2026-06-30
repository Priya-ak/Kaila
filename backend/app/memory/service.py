from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.memory.repository import MemoryRepository
from app.memory.schemas import MemoryCreate, MemoryList, MemoryResponse, MemoryUpdate


class MemoryService:
    def __init__(self, session: AsyncSession) -> None:
        self._repository = MemoryRepository(session)

    async def create(self, data: MemoryCreate) -> MemoryResponse:
        memory = await self._repository.create(data)
        return MemoryResponse.model_validate(memory)

    async def get_by_id(self, memory_id: int) -> MemoryResponse | None:
        memory = await self._repository.get_by_id(memory_id)
        if memory is None:
            return None
        return MemoryResponse.model_validate(memory)

    async def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> MemoryList:
        items, total = await self._repository.get_all(skip, limit)
        return MemoryList(
            items=[MemoryResponse.model_validate(m) for m in items],
            total=total,
            skip=skip,
            limit=limit,
        )

    async def update(
        self, memory_id: int, data: MemoryUpdate
    ) -> MemoryResponse | None:
        memory = await self._repository.update(memory_id, data)
        if memory is None:
            return None
        return MemoryResponse.model_validate(memory)

    async def delete(self, memory_id: int) -> bool:
        return await self._repository.delete(memory_id)

    async def search(
        self, q: str, skip: int = 0, limit: int = 100
    ) -> MemoryList:
        items, total = await self._repository.search(q, skip, limit)
        return MemoryList(
            items=[MemoryResponse.model_validate(m) for m in items],
            total=total,
            skip=skip,
            limit=limit,
        )
