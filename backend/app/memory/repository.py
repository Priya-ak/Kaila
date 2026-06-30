from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.memory.models import Memory
from app.memory.schemas import MemoryCreate, MemoryUpdate


class MemoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, data: MemoryCreate) -> Memory:
        memory = Memory(
            title=data.title,
            content=data.content,
            memory_type=data.memory_type,
            importance=data.importance,
            tags=data.tags,
            metadata_=data.metadata,
        )
        self._session.add(memory)
        await self._session.flush()
        await self._session.refresh(memory)
        return memory

    async def get_by_id(self, memory_id: int) -> Memory | None:
        result = await self._session.execute(
            select(Memory).where(Memory.id == memory_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self, skip: int = 0, limit: int = 100
    ) -> tuple[list[Memory], int]:
        count_result = await self._session.execute(func.count(Memory.id))
        total: int = count_result.scalar() or 0

        result = await self._session.execute(
            select(Memory).offset(skip).limit(limit).order_by(Memory.created_at.desc())
        )
        items = list(result.scalars().all())
        return items, total

    async def update(self, memory_id: int, data: MemoryUpdate) -> Memory | None:
        memory = await self.get_by_id(memory_id)
        if memory is None:
            return None

        update_data: dict[str, Any] = data.model_dump(exclude_unset=True)
        field_map = {
            "metadata": "metadata_",
        }

        for field, value in update_data.items():
            if value is not None:
                db_field = field_map.get(field, field)
                setattr(memory, db_field, value)

        memory.updated_at = datetime.now(UTC)
        await self._session.flush()
        await self._session.refresh(memory)
        return memory

    async def delete(self, memory_id: int) -> bool:
        memory = await self.get_by_id(memory_id)
        if memory is None:
            return False
        await self._session.delete(memory)
        await self._session.flush()
        return True

    async def search(
        self, q: str, skip: int = 0, limit: int = 100
    ) -> tuple[list[Memory], int]:
        pattern = f"%{q}%"
        count_result = await self._session.execute(
            select(func.count(Memory.id)).where(
                Memory.title.ilike(pattern) | Memory.content.ilike(pattern)
            )
        )
        total: int = count_result.scalar() or 0

        result = await self._session.execute(
            select(Memory)
            .where(Memory.title.ilike(pattern) | Memory.content.ilike(pattern))
            .offset(skip)
            .limit(limit)
            .order_by(Memory.created_at.desc())
        )
        items = list(result.scalars().all())
        return items, total
