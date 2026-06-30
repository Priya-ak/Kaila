from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.memory.schemas import MemoryCreate, MemoryList, MemoryResponse, MemoryUpdate
from app.memory.service import MemoryService
from app.memory.storage import get_db

router = APIRouter(prefix="/memory", tags=["memory"])


async def _get_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MemoryService:
    return MemoryService(db)


@router.post("/", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
async def create_memory(
    data: MemoryCreate,
    service: Annotated[MemoryService, Depends(_get_service)],
) -> MemoryResponse:
    return await service.create(data)


@router.get("/", response_model=MemoryList)
async def list_memories(
    service: Annotated[MemoryService, Depends(_get_service)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
) -> MemoryList:
    return await service.get_all(skip=skip, limit=limit)


@router.get("/search", response_model=MemoryList)
async def search_memories(
    service: Annotated[MemoryService, Depends(_get_service)],
    q: str = Query(..., min_length=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
) -> MemoryList:
    return await service.search(q=q, skip=skip, limit=limit)


@router.get("/{memory_id}", response_model=MemoryResponse)
async def get_memory(
    memory_id: int,
    service: Annotated[MemoryService, Depends(_get_service)],
) -> MemoryResponse:
    memory = await service.get_by_id(memory_id)
    if memory is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Memory with id {memory_id} not found",
        )
    return memory


@router.put("/{memory_id}", response_model=MemoryResponse)
async def update_memory(
    memory_id: int,
    data: MemoryUpdate,
    service: Annotated[MemoryService, Depends(_get_service)],
) -> MemoryResponse:
    memory = await service.update(memory_id, data)
    if memory is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Memory with id {memory_id} not found",
        )
    return memory


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_memory(
    memory_id: int,
    service: Annotated[MemoryService, Depends(_get_service)],
) -> None:
    deleted = await service.delete(memory_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Memory with id {memory_id} not found",
        )
